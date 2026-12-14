#!/usr/bin/env python3
"""Scan the repository (or the staged diff) for secrets.

Never prints the secret itself. Exit code 1 on a finding, 0 on clean.
This is a guard, not a guarantee: it does not replace care.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "_build"}
SKIP_FILES = {"scripts/scan_secrets.py"}
MAX_BYTES = 2_000_000

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{50,}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("OpenAI-style key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b")),
    ("Anthropic-style key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("Hugging Face token", re.compile(r"\bhf_[A-Za-z0-9]{30,}\b")),
    ("Stripe live key", re.compile(r"\bsk_live_[A-Za-z0-9]{20,}\b")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    (
        "credential in URI",
        re.compile(r"(?i)\b(?:postgres(?:ql)?|mongodb(?:\+srv)?|redis|mysql|amqp)://[^/\s:]+:[^@\s]+@"),
    ),
    (
        "assigned secret",
        re.compile(
            r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)\b"
            r"\s*[:=]\s*[\"']([^\"'\s]{12,})[\"']"
        ),
    ),
]

SECRET_NAMES = {
    ".env",
    ".npmrc",
    ".pypirc",
    "id_rsa",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    "credentials.json",
}
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".keystore", ".jks"}

PLACEHOLDER = re.compile(r"(?i)(?:<[^>]*>|\$\{|\{\{|example|placeholder|changeme|redacted|tbd|your[_-]|xxxx|⟦|\.\.\.)")


def is_placeholder(value: str) -> bool:
    return bool(PLACEHOLDER.search(value))


def git_files(staged: bool) -> list[Path]:
    cmd = ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"] if staged else ["git", "ls-files"]
    try:
        out = subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []
    return [ROOT / line.strip() for line in out.splitlines() if line.strip()]


def walk_files() -> list[Path]:
    files = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        files.append(path)
    return files


def candidate_files(staged: bool) -> list[Path]:
    files = git_files(staged)
    if not files:
        files = walk_files()
    out = []
    for path in files:
        if not path.exists() or not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel in SKIP_FILES:
            continue
        out.append(path)
    return sorted(set(out))


def bad_name(path: Path) -> str | None:
    name = path.name
    if name in SECRET_NAMES and name != ".env.example":
        return "secret-like file name"
    if path.suffix.lower() in SECRET_SUFFIXES:
        return "secret-like file extension"
    if name.startswith("service-account") and name.endswith(".json"):
        return "service-account file"
    return None


def staged_text(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    try:
        return subprocess.run(
            ["git", "show", f":{rel}"], cwd=ROOT, check=True, capture_output=True
        ).stdout.decode("utf-8", errors="replace")
    except (subprocess.CalledProcessError, FileNotFoundError):
        return path.read_text(encoding="utf-8", errors="replace")


def scan(staged: bool = False) -> list[tuple[str, int, str, str]]:
    findings: list[tuple[str, int, str, str]] = []
    for path in candidate_files(staged):
        rel = path.relative_to(ROOT).as_posix()
        reason = bad_name(path)
        if reason:
            findings.append((rel, 0, reason, ""))
            continue
        if path.stat().st_size > MAX_BYTES:
            continue
        try:
            text = staged_text(path) if staged else path.read_text(encoding="utf-8", errors="strict")
        except (UnicodeDecodeError, OSError):
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for label, pattern in PATTERNS:
                for match in pattern.finditer(line):
                    value = match.group(1) if match.lastindex else match.group(0)
                    if label == "assigned secret" and is_placeholder(value):
                        continue
                    masked = value[:4] + "***" if len(value) > 4 else "***"
                    findings.append((rel, lineno, label, masked))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan for secrets without printing them.")
    parser.add_argument("--staged", action="store_true", help="scan the staged diff only")
    args = parser.parse_args(argv)

    findings = scan(staged=args.staged)
    if not findings:
        print("PASS — no secrets detected")
        return 0

    print(f"FAIL — {len(findings)} potential secret(s) detected")
    for rel, lineno, label, masked in findings:
        location = f"{rel}:{lineno}" if lineno else rel
        print(f"  {location}: {label} ({masked})")
    print("\nRemove the value, rotate it if it was real, and see CONTRIBUTING.md §10.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
