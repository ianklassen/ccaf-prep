# Exercise 2 — Claude Code Team Workflow

**Domains reinforced:** 3 (Claude Code Configuration & Workflows) · 2 (Tool Design & MCP Integration)

## Objective

Configure CLAUDE.md hierarchies, path-specific rules, skills, and MCP server scoping the way a
real multi-developer project would need them. This is the highest-leverage exercise if Claude
Code tooling is newer ground than the Agent SDK / API side.

## What's here

- `CLAUDE.md` — project-level template. Fill in real conventions.
- `.claude/rules/api-conventions.md` — path-scoped rule (`paths: ["src/api/**/*"]`)
- `.claude/rules/testing.md` — path-scoped rule (`paths: ["**/*.test.*"]`) demonstrating why
  glob-pattern rules beat directory-level CLAUDE.md files for conventions spread across a
  codebase (Task 3.3)
- `.claude/skills/code-review/SKILL.md` — a skill with `context: fork` and `allowed-tools`
  frontmatter
- `.claude/commands/review.md` — a project-scoped slash command
- `.mcp.json` — MCP server config template with environment variable expansion
- `checklist.md` — maps every step below to the exact task statement it drills

## Steps

1. **CLAUDE.md hierarchy.** Fill in `CLAUDE.md` with real project-level standards. If you have
   an actual repo handy, also create `~/.claude/CLAUDE.md` with a personal preference and confirm
   it does *not* get committed / shared with teammates (Task 3.1) — user-level settings apply
   only to you.
2. **Path-specific rules.** Open `.claude/rules/testing.md` and `.claude/rules/api-conventions.md`.
   Edit a file matching each glob and confirm (via `/memory` in an actual Claude Code session)
   that only the matching rule loads.
3. **Skill isolation.** Fill in `.claude/skills/code-review/SKILL.md`. Invoke it and confirm the
   skill's verbose output stays out of your main conversation context (`context: fork`).
4. **Slash command.** Fill in `.claude/commands/review.md`. Confirm it's available after a fresh
   clone without any personal setup — that's the point of `.claude/commands/` vs.
   `~/.claude/commands/`.
5. **MCP server scoping.** Fill in `.mcp.json` with a real or mock server, using `${VAR}` syntax
   for any token. Add a personal experimental server to `~/.claude.json` and confirm both are
   available simultaneously in a session.
6. **Plan mode vs. direct execution.** Pick three tasks of different sizes (a one-line bug fix, a
   multi-file refactor, an ambiguous new feature) and run each through Claude Code, choosing plan
   mode or direct execution deliberately. Note in `checklist.md` which you picked and why —
   this maps to Task 3.4, which is tested heavily via scenario judgment, not recall.

## Self-check

- [ ] Can explain the difference between `~/.claude/CLAUDE.md`, `.claude/CLAUDE.md`, and a
      subdirectory `CLAUDE.md` without looking it up
- [ ] Path-scoped rule only loads on matching files, verified with `/memory`
- [ ] Skill runs isolated via `context: fork` and doesn't pollute the main session
- [ ] Can state from memory: project commands live in `.claude/commands/`, personal in
      `~/.claude/commands/`
- [ ] `.mcp.json` uses `${VAR}` expansion, no secrets committed in plaintext
- [ ] Chose plan mode for the architectural task, direct execution for the well-scoped one, and
      can articulate why in one sentence each
