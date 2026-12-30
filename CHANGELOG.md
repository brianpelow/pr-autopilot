# Changelog

## [Unreleased]

## 2026-12-30

### Fixed
- Git errors produced an empty description instead of a message.
- File counts were parsed from text meant for people; they now use `--numstat`.
- Labels matched inside longer words.

### Added
- First architecture decision record: labels come from the diff, prose may come from a model.
- Security policy.

### Security
- GitHub Actions are pinned to commit hashes, and workflows run with read-only tokens unless a job needs more.
- The dependency lock file is committed, checked in CI and refreshed.

## [0.1.0] - 2026-04-12

### Added
- `generate` command — AI-generated PR descriptions from git diff
- `review` command — suggest reviewers based on changed files
- `label` command — auto-label PRs by change type
- `hook install` command — install as a git prepare-commit-msg hook
- Fintech-aware change classification
- Nightly agent workflow