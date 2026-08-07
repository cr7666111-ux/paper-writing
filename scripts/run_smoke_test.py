from __future__ import annotations

import platform
import time


def main() -> None:
    print("python:", platform.python_version())

    try:
        import torch
    except Exception as exc:
        print("torch import failed:", repr(exc))
        return

    print("torch:", torch.__version__)
    print("cuda available:", torch.cuda.is_available())
    if not torch.cuda.is_available():
        print("No CUDA GPU detected. This is fine on the local laptop; run server experiments on AutoDL.")
        return

    device = torch.device("cuda")
    x = torch.randn(2048, 2048, device=device)
    torch.cuda.synchronize()
    start = time.perf_counter()
    for _ in range(20):
        x = x @ x
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start
    print(f"matmul smoke test: {elapsed:.3f}s")
    print("gpu:", torch.cuda.get_device_name(0))
    print(f"memory allocated: {torch.cuda.memory_allocated() / 1024**3:.2f} GB")


if __name__ == "__main__":
    main()

