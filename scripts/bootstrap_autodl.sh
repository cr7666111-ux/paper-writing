#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

if [[ -f scripts/env_autodl.sh ]]; then
  source scripts/env_autodl.sh
fi

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  if command -v python >/dev/null 2>&1; then
    PYTHON_BIN="$(command -v python)"
  elif command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="$(command -v python3)"
  elif [[ -x /root/miniconda3/bin/python ]]; then
    PYTHON_BIN="/root/miniconda3/bin/python"
  else
    echo "No Python interpreter found."
    exit 1
  fi
fi

echo "Python: $PYTHON_BIN"
echo "PIP_INDEX_URL: ${PIP_INDEX_URL:-default}"
echo "PIP_CACHE_DIR: ${PIP_CACHE_DIR:-default}"
echo "HF_HOME: ${HF_HOME:-default}"
echo "Project root: $PROJECT_ROOT"
echo "Upgrading pip tooling..."
"$PYTHON_BIN" -m pip install --upgrade pip setuptools wheel

echo "Installing server dependencies..."
"$PYTHON_BIN" -m pip install -r requirements-server.txt

echo "Registering Jupyter kernel..."
"$PYTHON_BIN" -m ipykernel install --user --name paperlab --display-name "paperlab"

mkdir -p papers notes results/figures results/tables experiments/vla_latency experiments/fl_hardware experiments/notebooks data/raw data/processed logs

echo
echo "Environment check:"
PYTHON_BIN="$PYTHON_BIN" bash scripts/check_server_gpu.sh

echo
echo "Done. Next:"
echo "1. Start JupyterLab from the AutoDL console or run: jupyter lab --ip 0.0.0.0 --allow-root"
echo "2. Run smoke tests before long experiments."
