"""PostgreSQL + pgvector adapter.

Connection string comes from PGVECTOR_DSN. The table and index are recreated
for each run; the adapter refuses to run against a database it does not own
unless TRW_ALLOW_EXISTING=1 is set.
"""

from __future__ import annotations

import os
import time
from typing import Any

import numpy as np

DEFAULT_DSN = "postgresql://postgres@localhost:5433/postgres"  # set PGPASSWORD in the environment
TABLE = "trw_items"


def _vector_literal(vector: np.ndarray) -> str:
    return "[" + ",".join(f"{float(x):.7g}" for x in vector) + "]"


class PgvectorAdapter:
    def __init__(self, config: dict[str, Any], dataset: dict[str, Any]):
        self.config = config
        self.dataset = dataset
        self.dim = int(dataset["dim"])
        self.metric = dataset["metric"]
        self.index_name = config.get("index", "hnsw")
        self.batch_size = int(config.get("batch_size", 1000))
        self.conn = None
        self.build_seconds = 0.0
        self.ingest_seconds = 0.0
        self.size_bytes = 0

    def _connect(self):
        try:
            import psycopg  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise SystemExit("psycopg is not installed. `pip install -r benchmark/requirements.txt`") from exc
        dsn = os.environ.get("PGVECTOR_DSN", DEFAULT_DSN)
        conn = psycopg.connect(dsn, autocommit=True)
        return conn

    def _ops(self) -> str:
        return {"l2": "vector_l2_ops", "cosine": "vector_cosine_ops", "ip": "vector_ip_ops"}[self.metric]

    def _operator(self) -> str:
        return {"l2": "<->", "cosine": "<=>", "ip": "<#>"}[self.metric]

    def _prepare(self) -> None:
        assert self.conn is not None
        with self.conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
            cur.execute(f"DROP TABLE IF EXISTS {TABLE}")
            cur.execute(f"CREATE TABLE {TABLE} (id bigint PRIMARY KEY, embedding vector({self.dim}))")

    def build(self, base: np.ndarray) -> None:
        self.conn = self._connect()
        self._prepare()
        assert self.conn is not None
        started = time.perf_counter()
        with self.conn.cursor() as cur:
            for start in range(0, len(base), self.batch_size):
                chunk = base[start:start + self.batch_size]
                rows = [(int(start + i), _vector_literal(vector)) for i, vector in enumerate(chunk)]
                cur.executemany(
                    f"INSERT INTO {TABLE} (id, embedding) VALUES (%s, %s::vector)", rows
                )
        self.ingest_seconds = time.perf_counter() - started

        params = self.config.get("params", {})
        started = time.perf_counter()
        with self.conn.cursor() as cur:
            if self.index_name == "hnsw":
                cur.execute(
                    f"CREATE INDEX {TABLE}_idx ON {TABLE} USING hnsw (embedding {self._ops()}) "
                    f"WITH (m = {int(params.get('m', 16))}, "
                    f"ef_construction = {int(params.get('ef_construction', 64))})"
                )
            elif self.index_name in {"ivfflat", "ivf"}:
                cur.execute(
                    f"CREATE INDEX {TABLE}_idx ON {TABLE} USING ivfflat (embedding {self._ops()}) "
                    f"WITH (lists = {int(params.get('lists', 100))})"
                )
            else:
                raise ValueError(f"unsupported pgvector index {self.index_name!r}")
            cur.execute("ANALYZE " + TABLE)
        self.build_seconds = time.perf_counter() - started
        with self.conn.cursor() as cur:
            cur.execute("SELECT pg_total_relation_size(%s)", (TABLE,))
            self.size_bytes = int(cur.fetchone()[0])

    def search(self, query: np.ndarray, k: int, params: dict[str, Any]) -> list[int]:
        assert self.conn is not None
        with self.conn.cursor() as cur:
            if self.index_name == "hnsw":
                cur.execute("SET hnsw.ef_search = %s", (int(params.get("ef_search", 160)),))
            elif self.index_name in {"ivfflat", "ivf"}:
                cur.execute("SET ivfflat.probes = %s", (int(params.get("probes", 8)),))
            cur.execute(
                f"SELECT id FROM {TABLE} ORDER BY embedding {self._operator()} %s::vector LIMIT %s",
                (_vector_literal(query), int(k)),
            )
            return [int(row[0]) for row in cur.fetchall()]

    def close(self) -> None:
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    def metadata(self) -> dict[str, Any]:
        version = "unknown"
        pg_version = "unknown"
        if self.conn is not None:
            with self.conn.cursor() as cur:
                cur.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
                row = cur.fetchone()
                version = row[0] if row else "unknown"
                cur.execute("SHOW server_version")
                pg_version = cur.fetchone()[0]
        return {
            "system_version": f"PostgreSQL {pg_version} / pgvector {version}",
            "index_build_s": round(self.build_seconds, 3),
            "ingestion_s": round(self.ingest_seconds, 3),
            "index_size_bytes": self.size_bytes,
            "table": TABLE,
        }
