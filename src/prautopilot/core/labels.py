"""PR label classification logic."""

from __future__ import annotations

import re

from prautopilot.core.diff import DiffSummary

LABEL_RULES: list[tuple[str, list[str]]] = [
    ("breaking-change", ["BREAKING", "breaking change", "incompatible"]),
    ("security", ["auth", "crypt", "secret", "token", "permission", "vulnerability", "CVE"]),
    (
        "infrastructure",
        ["dockerfile", "docker-compose", "terraform", ".yml", ".yaml", "kubernetes", "helm"],
    ),
    ("dependencies", ["requirements", "pyproject", "package.json", "uv.lock", "poetry.lock"]),
    ("documentation", [".md", ".rst", "docs/", "README"]),
    ("testing", ["test_", "_test", "spec.", ".test.", "conftest"]),
    ("database", ["migration", "schema", "alembic", "flyway", "sql"]),
    ("compliance", ["audit", "compliance", "regulatory", "pci", "sox", "gdpr"]),
]


def _mentions(content: str, keyword: str) -> bool:
    """Match at the start of a word, so "auth" finds "auth_token" but not "author"."""
    if not keyword[0].isalnum():
        return keyword in content
    tail = r"(?!or)" if keyword == "auth" else ""
    return re.search(r"(?<![a-z0-9])" + re.escape(keyword) + tail, content) is not None


def suggest_labels(diff: DiffSummary) -> list[str]:
    """Suggest GitHub labels based on changed files and diff content."""
    labels: set[str] = set()
    changed = [
        line
        for line in diff.raw.splitlines()
        if line[:1] in "+-" and not line.startswith(("+++", "---"))
    ]
    content = "\n".join([*changed, *diff.files_changed]).lower()

    for label, keywords in LABEL_RULES:
        if any(_mentions(content, kw.lower()) for kw in keywords):
            labels.add(label)

    if diff.insertions > 300:
        labels.add("large-change")

    if not labels:
        labels.add("enhancement")

    return sorted(labels)
