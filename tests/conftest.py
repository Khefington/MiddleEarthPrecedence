"""Shared helpers for the tests. Each Ansible ladder run happens once per session."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import peel  # noqa: E402

_LADDER: dict[int, tuple[int | None, str, str]] = {}


def ladder_result(level: int) -> tuple[int | None, str, str]:
    """peel(level), cached so the doc tests reuse the precedence tests' runs."""
    if level not in _LADDER:
        _LADDER[level] = peel.peel(level)
    return _LADDER[level]


@pytest.fixture
def repo_copy(tmp_path: Path) -> Path:
    """A throwaway copy of the repo with an empty fact cache."""
    work = tmp_path / "repo"
    shutil.copytree(peel.REPO, work, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache"))
    shutil.rmtree(work / "fact_cache")
    (work / "fact_cache").mkdir()
    return work
