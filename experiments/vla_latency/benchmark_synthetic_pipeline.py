from __future__ import annotations

import argparse
import csv
import itertools
import sys
import statistics
from pathlib import Path
from typing import Any

import torch
import torch.nn as nn
import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from project_paths import output_path


class SyntheticVLAPipeline(nn.Module):
    """Small VLA-like pipeline for infrastructure smoke tests only."""

    def __init__(self, action_dim: int = 7, hidden_dim: int = 384) -> None:
        super().__init__()
        self.vision = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=7, stride=4, padding=3),
            nn.GELU(),
            nn.Conv2d(32, 96, kernel_size=3, stride=2, padding=1),
            nn.GELU(),
            nn.Conv2d(96, hidden_dim, kernel_size=3, stride=2, padding=1),
            nn.GELU(),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.policy = nn.Sequential(
            nn.Linear(hidden_dim + 16, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, action_dim),
        )

    def forward(self, images: torch.Tensor, state: torch.Tensor, action_chunk: int) -> torch.Tensor:
        features = self.vision(images).flatten(1)
        x = torch.cat([features, state], dim=1)
        action = self.policy(x)
        return action[:, None, :].repeat(1, action_chunk, 1)


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return float("nan")
    ordered = sorted(values)
    idx = min(len(ordered) - 1, round((pct / 100) * (len(ordered) - 1)))
    return ordered[idx]


def load_config(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_case(
    model: nn.Module,
    resolution: tuple[int, int],
    action_chunk: int,
    frame_skip: int,
    precision: str,
    warmup_runs: int,
    timed_runs: int,
    device: torch.device,
) -> dict[str, Any]:
    height, width = resolution
    image = torch.randn(1, 3, height, width, device=device)
    state = torch.randn(1, 16, device=device)

    dtype = torch.float16 if precision == "fp16" and device.type == "cuda" else torch.float32
    model = model.to(device=device)
    if dtype == torch.float16:
        model = model.half()
        image = image.half()
        state = state.half()
    model.eval()

    with torch.inference_mode():
        for _ in range(warmup_runs):
            _ = model(image, state, action_chunk)
        if device.type == "cuda":
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()

        latencies_ms: list[float] = []
        for _ in range(timed_runs):
            if device.type == "cuda":
                start = torch.cuda.Event(enable_timing=True)
                end = torch.cuda.Event(enable_timing=True)
                start.record()
                _ = model(image, state, action_chunk)
                end.record()
                torch.cuda.synchronize()
                latencies_ms.append(float(start.elapsed_time(end)))
            else:
                import time

                t0 = time.perf_counter()
                _ = model(image, state, action_chunk)
                latencies_ms.append((time.perf_counter() - t0) * 1000)

    p50 = statistics.median(latencies_ms)
    p95 = percentile(latencies_ms, 95)
    p99 = percentile(latencies_ms, 99)
    gpu_mem_peak_gb = (
        torch.cuda.max_memory_allocated(device=device) / 1024**3 if device.type == "cuda" else 0.0
    )

    quality_proxy = max(0.0, 1.0 - 0.00015 * (height * width / 224 / 224) - 0.015 * (frame_skip - 1))

    return {
        "method": "synthetic_vla_like_smoke",
        "model": "synthetic_vla_like",
        "precision": precision,
        "resolution": f"{height}x{width}",
        "action_chunk": action_chunk,
        "frame_skip": frame_skip,
        "latency_budget_ms": "",
        "p50_ms": round(p50, 4),
        "p95_ms": round(p95, 4),
        "p99_ms": round(p99, 4),
        "gpu_mem_peak_gb": round(gpu_mem_peak_gb, 4),
        "action_error": "",
        "trajectory_deviation": "",
        "success_proxy": round(quality_proxy, 4),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/vla_latency_baseline.yaml"))
    parser.add_argument("--out", type=Path, default=output_path("results", "tables", "vla_latency_synthetic_smoke.csv"))
    parser.add_argument("--warmup-runs", type=int, default=5)
    parser.add_argument("--timed-runs", type=int, default=20)
    parser.add_argument("--precision", choices=["fp32", "fp16"], default="fp16")
    parser.add_argument("--smoke", action="store_true", help="Use a tiny sweep for fast validation.")
    args = parser.parse_args()

    cfg = load_config(args.config)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    resolutions = [tuple(x) for x in cfg["inputs"]["image_resolutions"]]
    chunks = cfg["inputs"]["action_chunk_sizes"]
    frame_skips = cfg["inputs"]["frame_skip"]
    if args.smoke:
        resolutions = resolutions[:2]
        chunks = chunks[:2]
        frame_skips = frame_skips[:1]

    rows = []
    for resolution, action_chunk, frame_skip in itertools.product(resolutions, chunks, frame_skips):
        model = SyntheticVLAPipeline()
        rows.append(
            run_case(
                model=model,
                resolution=resolution,
                action_chunk=int(action_chunk),
                frame_skip=int(frame_skip),
                precision=args.precision,
                warmup_runs=args.warmup_runs,
                timed_runs=args.timed_runs,
                device=device,
            )
        )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"wrote {len(rows)} rows to {args.out}")
    print(rows[:2])


if __name__ == "__main__":
    main()
