# ADR 0001: Labels come from the diff, prose may come from a model

**Status:** Accepted
**Date:** 2026-12-30

## Context

A pull request description is read as a statement by its author.

## Decision

1. Size, labels and reviewers are derived from the diff with rules.
2. A model, when configured, writes only the description.
3. A git error stops the command.

## Consequences

The description still needs reading before it is posted.
