from __future__ import annotations

import os
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent
PROJECT_NAME = REPO_ROOT.name


def project_output_root() -> Path:
    """Return the project artifact root.

    Windows local outputs default to E:/chatgpt/<project-name> so generated
    papers, logs, figures, tables, notebooks, and temporary QA files do not
    accumulate on C:. On Linux servers, outputs stay inside the repo unless an
    environment variable overrides this behavior.
    """

    explicit_root = os.environ.get("CHATGPT_PROJECT_OUTPUT_ROOT")
    if explicit_root:
        return Path(explicit_root)

    base_root = os.environ.get("CHATGPT_OUTPUT_BASE") or os.environ.get("CHATGPT_OUTPUT_ROOT")
    if base_root:
        base_path = Path(base_root)
        return base_path if base_path.name == PROJECT_NAME else base_path / PROJECT_NAME

    if os.name == "nt":
        return Path("E:/chatgpt") / PROJECT_NAME

    return REPO_ROOT


def output_path(*parts: str) -> Path:
    return project_output_root().joinpath(*parts)
