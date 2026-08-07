#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"
source scripts/env_autodl.sh

"$PYTHON_BIN" -m jupyter lab \
  --ip 0.0.0.0 \
  --port "${JUPYTER_PORT:-8888}" \
  --allow-root \
  --no-browser \
  --notebook-dir "$PROJECT_ROOT"

