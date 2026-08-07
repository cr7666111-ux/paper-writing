#!/usr/bin/env bash

export PYTHON_BIN="${PYTHON_BIN:-/root/miniconda3/bin/python}"
export PIP_INDEX_URL="${PIP_INDEX_URL:-https://pypi.tuna.tsinghua.edu.cn/simple}"
export PIP_CACHE_DIR="${PIP_CACHE_DIR:-/root/autodl-tmp/pip_cache}"
export HF_HOME="${HF_HOME:-/root/autodl-tmp/hf_home}"
export HF_HUB_CACHE="${HF_HUB_CACHE:-/root/autodl-tmp/hf_home/hub}"
export TRANSFORMERS_CACHE="${TRANSFORMERS_CACHE:-/root/autodl-tmp/hf_home/transformers}"
export HF_DATASETS_CACHE="${HF_DATASETS_CACHE:-/root/autodl-tmp/hf_home/datasets}"
export WANDB_DIR="${WANDB_DIR:-/root/autodl-tmp/wandb}"

mkdir -p "$PIP_CACHE_DIR" "$HF_HOME" "$HF_HUB_CACHE" "$TRANSFORMERS_CACHE" "$HF_DATASETS_CACHE" "$WANDB_DIR"
