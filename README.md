# 论文写作与实验项目

本项目用于推进两篇论文：

1. 面向端侧具身智能的 VLA 模型时延感知推理优化方法
2. 面向异构端侧芯片的硬件感知联邦学习与轻量模型协同优化方法

## 工作流

- 本地电脑：写作、文献管理、轻量调试、结果分析、画图。
- AutoDL 服务器：VLA 推理实验、联邦学习批量仿真、模型量化与性能测试。

你的本机是 R5 5500U + Radeon Vega 7 + 8GB 内存，没有 CUDA GPU，不适合直接跑 VLA 主实验。主实验建议租用 AutoDL 的 24GB 以上显存 GPU。

## 目录

- `papers/`：论文 PDF、LaTeX/Word 草稿。
- `notes/`：文献笔记、周报、想法记录。
- `experiments/vla_latency/`：第一篇 VLA 时延感知推理优化实验。
- `experiments/fl_hardware/`：第二篇硬件感知联邦学习实验。
- `experiments/notebooks/`：实验分析 notebook。
- `results/figures/`：论文图片。
- `results/tables/`：论文表格。
- `scripts/`：本地和服务器初始化、检查、实验辅助脚本。
- `configs/`：实验配置。
- `docs/`：操作清单和环境说明。

## 先读

- `论文写作计划.md`
- `docs/autodl_setup.md`
- `docs/action_items.md`

## Output Location

Local generated artifacts are stored outside the C: workspace by default:

- Base folder: `E:\chatgpt`
- Project artifact folder: `E:\chatgpt\论文写作`
- Typical outputs: `docs/`, `notes/`, `results/`, `logs/`, `tmp/`, `data/`, `papers/`, and local runtime files under `_runtime/`

The C: workspace should keep source files and configuration only. Python scripts use `project_paths.py`; PowerShell scripts use `scripts/project_paths.ps1`. Override with `CHATGPT_PROJECT_OUTPUT_ROOT` for one project or `CHATGPT_OUTPUT_BASE` for all projects.
