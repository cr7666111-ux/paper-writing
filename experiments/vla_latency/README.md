# VLA 时延感知推理优化实验

第一阶段只追求跑通闭环：

1. 加载一个 VLA 或 VLA-like baseline。
2. 对视觉编码、动作解码、后处理分别计时。
3. 输出 CSV：方法、分辨率、量化级别、action chunk、p50/p95/p99、显存峰值。
4. 画 latency-accuracy tradeoff。

优先用 `configs/vla_latency_baseline.yaml` 管实验参数。

## 第一个可接受结果

即使暂时没有真实机器人仿真，也要先得到：

- FP16 baseline latency。
- 4-bit 或 INT8 latency。
- 降分辨率 latency。
- 一个动态时延预算策略的初版结果。

## 当前 smoke test

`benchmark_synthetic_pipeline.py` 只用于验证实验管线，不作为论文主结果。

```bash
source scripts/env_autodl.sh
/root/miniconda3/bin/python experiments/vla_latency/benchmark_synthetic_pipeline.py --smoke
```
