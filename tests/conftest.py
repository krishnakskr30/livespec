"""Test fixtures shared across the LiveSpec test suite."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

_REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def repo_root() -> Path:
    return _REPO_ROOT


@pytest.fixture
def clone_example(tmp_path: Path):
    """Return a callable that clones a repo-relative example into a tmp dir."""

    def _clone(name: str) -> Path:
        src = _REPO_ROOT / "examples" / name
        dst = tmp_path / name
        shutil.copytree(src, dst)
        return dst

    return _clone
