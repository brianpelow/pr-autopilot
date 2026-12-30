"""Diffs come from a real repository."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from prautopilot.core.diff import DiffError, DiffSummary, get_diff
from prautopilot.core.labels import suggest_labels


def git(repo: Path, *args: str) -> None:
    who = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run(["git", "-C", str(repo), *who, *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "start")
    git(tmp_path, "checkout", "-q", "-b", "feature")
    return tmp_path


def test_long_paths_are_not_shortened(repo: Path) -> None:
    name = "a_very_long_directory_name/" * 5 + "module_with_a_long_name.py"
    (repo / name).parent.mkdir(parents=True)
    (repo / name).write_text("x = 1\ny = 2\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "add")
    diff = get_diff("main", repo)
    assert diff.files_changed == [name]
    assert (diff.insertions, diff.deletions) == (2, 0)


def test_a_missing_base_branch_is_an_error(repo: Path) -> None:
    with pytest.raises(DiffError):
        get_diff("no-such-branch", repo)


def test_author_is_not_a_security_change() -> None:
    diff = DiffSummary("+author = 'x'\n token context", ["a.py"], 1, 0, "b", "main")
    assert "security" not in suggest_labels(diff)
