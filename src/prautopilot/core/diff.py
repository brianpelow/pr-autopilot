"""Git diff extraction and processing."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DiffSummary:
    """Processed summary of a git diff."""

    raw: str
    files_changed: list[str]
    insertions: int
    deletions: int
    branch: str
    base_branch: str

    @property
    def is_empty(self) -> bool:
        return not self.raw.strip()

    @property
    def stat_line(self) -> str:
        return (
            f"{len(self.files_changed)} file(s) changed, "
            f"+{self.insertions} insertions, -{self.deletions} deletions"
        )

    def truncated(self, max_lines: int = 500) -> str:
        lines = self.raw.splitlines()
        if len(lines) <= max_lines:
            return self.raw
        kept = lines[:max_lines]
        kept.append(
            f"\n... diff truncated at {max_lines} lines ({len(lines) - max_lines} more) ..."
        )
        return "\n".join(kept)


def get_current_branch(repo_path: Path = Path(".")) -> str:
    result = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        cwd=repo_path,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


class DiffError(RuntimeError):
    """git could not produce a diff, for example because the base branch does not exist."""


def _git_diff(repo_path: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "diff", *args], cwd=repo_path, capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise DiffError(result.stderr.strip() or "git diff failed")
    return result.stdout


def get_diff(base_branch: str = "main", repo_path: Path = Path(".")) -> DiffSummary:
    """Get the diff between the current branch and the base branch."""
    commits = f"{base_branch}...HEAD"
    raw_diff = _git_diff(repo_path, commits, "--")

    # --numstat gives full paths. --stat shortens long ones to ".../name".
    files_changed: list[str] = []
    insertions = deletions = 0
    fields = _git_diff(repo_path, "--numstat", "--no-renames", "-z", commits, "--").split("\0")
    for line in filter(None, fields):
        added, removed, path = line.split("\t", 2)
        files_changed.append(path)
        insertions += int(added) if added != "-" else 0
        deletions += int(removed) if removed != "-" else 0

    return DiffSummary(
        raw=raw_diff,
        files_changed=files_changed,
        insertions=insertions,
        deletions=deletions,
        branch=get_current_branch(repo_path),
        base_branch=base_branch,
    )
