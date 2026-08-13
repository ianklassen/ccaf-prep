---
name: dep-audit
description: Walk the dependency graph and report unpinned, stale, or duplicated packages
context: fork
allowed-tools: Read, Grep, Glob
argument-hint: <package-directory, e.g. packages/api>
---
# Dependency audit

Traversal output runs to hundreds of lines, so this skill declares
`context: fork` — it executes in an isolated subagent and returns only
the summary, leaving the main conversation clean.

`allowed-tools` is read-only on purpose: an audit has no business
writing files, and that restriction holds regardless of what the prompt
asks for.

## Steps
1. Glob for every `package.json` under the target directory.
2. Read each and collect direct dependencies with their version ranges.
3. Grep the lockfile for duplicated major versions of the same package.
4. Report: unpinned ranges, packages behind by a major, duplicates.
