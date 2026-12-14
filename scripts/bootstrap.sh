#!/usr/bin/env bash
# Bootstrap a clone. Sets local git identity, hooks, and checks the toolchain.
# Usage: ./scripts/bootstrap.sh "Your Name" "you@example.com"
set -euo pipefail

if [[ $# -ne 2 ]]; then
  printf 'Usage: %s "Your Name" "you@example.com"\n' "$0" >&2
  exit 2
fi

NAME="$1"
EMAIL="$2"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT"

if [[ ! -d .git ]]; then
  printf 'error: %s is not a git clone\n' "$ROOT" >&2
  exit 1
fi

git config user.name "$NAME"
git config user.email "$EMAIL"
git config core.hooksPath scripts/hooks
chmod +x scripts/hooks/pre-commit scripts/hooks/pre-push 2>/dev/null || true
git config pull.rebase true
git config fetch.prune true

printf 'Git identity: %s <%s>\n' "$(git config user.name)" "$(git config user.email)"
printf 'Hooks path:   %s\n' "$(git config core.hooksPath)"

python3 - <<'PY'
import sys
print(f"Python:       {sys.version.split()[0]}")
if sys.version_info < (3, 10):
    print("error: Python 3.10 or newer is required", file=sys.stderr)
    raise SystemExit(1)
PY

if command -v docker >/dev/null 2>&1; then
  printf 'Docker:       %s\n' "$(docker --version)"
else
  printf 'Docker:       not found (needed for pgvector, Qdrant, MongoDB)\n'
fi

mkdir -p results/raw results/processed figures
printf '\nNext:\n'
printf '  python scripts/session.py resume H     # H, Y, B or N\n'
printf '  python scripts/check_repo.py\n'
printf '  cat plan/sprint/D1.md\n\n'
printf 'Data lives outside the repository. Set TRW_DATA_DIR (default: ../trw-data).\n'
