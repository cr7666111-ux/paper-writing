#!/usr/bin/env bash
set -euo pipefail

if [[ -f scripts/env_autodl.sh ]]; then
  source scripts/env_autodl.sh
fi

echo "== NVIDIA GPU =="
nvidia-smi || true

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

echo
echo "== Python / PyTorch / CUDA =="
echo "python_bin: $PYTHON_BIN"
"$PYTHON_BIN" - <<'PY'
import platform
print("python:", platform.python_version())
try:
    import torch
    print("torch:", torch.__version__)
    print("cuda available:", torch.cuda.is_available())
    print("cuda version:", torch.version.cuda)
    if torch.cuda.is_available():
        print("gpu count:", torch.cuda.device_count())
        for i in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(i)
            print(f"gpu {i}: {props.name}, {props.total_memory / 1024**3:.1f} GB")
except Exception as exc:
    print("torch check failed:", repr(exc))
PY

echo
echo "== Disk =="
df -h .
