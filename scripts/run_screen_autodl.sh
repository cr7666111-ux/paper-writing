#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: bash scripts/run_screen_autodl.sh <session_name> <command...>"
  echo "Example: bash scripts/run_screen_autodl.sh smoke '/root/miniconda3/bin/python scripts/run_smoke_test.py'"
  exit 1
fi

SESSION_NAME="$1"
shift

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

mkdir -p logs

screen -S "$SESSION_NAME" -dm bash -lc "source scripts/env_autodl.sh && cd '$PROJECT_ROOT' && $* 2>&1 | tee 'logs/${SESSION_NAME}.log'"

echo "Started screen session: $SESSION_NAME"
echo "View live output: screen -r $SESSION_NAME"
echo "Tail log: tail -f logs/${SESSION_NAME}.log"

