# Why each piece sits where it does

- **`CLAUDE.md` at the project root**, not `~/.claude/CLAUDE.md`. User-level
  config never reaches teammates through version control — the symptom is a
  new engineer whose Claude Code ignores every convention on day one.
- **`@import` into `standards/`** keeps the always-loaded file short while the
  detail stays in one place instead of being copy-pasted per package.
- **`.claude/rules/testing.md`** uses `**/*.test.tsx` because test files are
  scattered beside their components. A directory `CLAUDE.md` is directory-bound
  and cannot express that. `terraform.md` could have been a directory
  `CLAUDE.md` — the subtree is contiguous — but keeping both as rules puts all
  conditional context in one place.
- **`.claude/commands/review.md`**, not `~/.claude/commands/`, because the whole
  team should get `/review` on clone.
- **`context: fork`** isolates the audit's verbose output. **`allowed-tools`**
  is what actually prevents it writing files — forking isolates context, not
  capability. **`argument-hint`** prompts for the target directory when the
  skill is invoked bare.
- **`.mcp.json` is project-scoped** so the team shares the same servers, with
  `${GITHUB_TOKEN}` expansion so no credential is committed. A personal or
  flaky experimental server belongs in `~/.claude.json` instead — tools from
  both scopes are discovered at connection time and available together.
