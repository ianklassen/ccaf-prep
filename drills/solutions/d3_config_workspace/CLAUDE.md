# Acme Platform — project standards

Universal conventions. Topic detail lives in `.claude/rules/` and loads
conditionally; anything here loads on every session, so keep it short.

## Always
- Conventional Commits for every commit message.
- No `console.log` in committed code; use the `logger` module.
- Public functions carry a docstring stating failure behaviour.

## Imports
@standards/error-handling.md
@standards/review-checklist.md

## Verifying what loaded
Run `/memory` to see which memory files are active. If behaviour differs
between two engineers on the same repo, that is the first thing to check —
usually one of them has a `~/.claude/CLAUDE.md` the other does not.
