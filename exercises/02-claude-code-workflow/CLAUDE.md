# Project Standards

<!--
Project-level CLAUDE.md. Lives at the repo root or in .claude/CLAUDE.md.
Applies to every developer via version control (unlike ~/.claude/CLAUDE.md,
which is user-level and never shared -- Task 3.1).
-->

## Stack

TODO: languages, frameworks, package manager

## Coding conventions

TODO: universal standards that apply everywhere in the repo. Anything that
only applies to a subset of files (API handlers, test files, Terraform)
belongs in .claude/rules/ instead -- see Task 3.3 on why glob-scoped rules
beat directory-level CLAUDE.md files for conventions spread across many
directories.

## Modular imports

<!--
TODO: use @import to pull in package-specific standards rather than one
monolithic file. Example:

@import ./docs/standards/api.md
@import ./docs/standards/frontend.md
-->

## Testing

TODO: how to run tests, what coverage is expected, fixture conventions.
(This also feeds Claude Code in CI -- see Task 3.6: CLAUDE.md is how you give
CI-invoked Claude Code project context like testing standards and review
criteria.)
