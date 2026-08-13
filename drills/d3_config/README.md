# DRILL D3 — Configure a Claude Code project

**Objectives:** 3.1 (hierarchy, `@import`, modularity), 3.2 (commands, skills,
frontmatter), 3.3 (path-scoped rules), 2.4 (MCP scoping and credentials)

Domain 3 is 20% of the exam and almost all of it is config mechanics — which
file, which scope, which frontmatter key. You cannot reason your way to
`argument-hint`; you either built one or you didn't.

Build the tree by hand in `workspace/`. Then run the linter, which reads the
files back and tells you what's missing.

```bash
python3 harness/config_lint.py d3_config/workspace   # or: pytest d3_config -q
```

## What to build

Inside `d3_config/workspace/`:

1. **A project-level `CLAUDE.md`** with your universal standards. Keep it under
   200 lines — it loads on every session.
2. **At least one standards file referenced via `@import`** from that
   `CLAUDE.md`, so the always-loaded surface stays small.
3. **At least two files in `.claude/rules/`**, each with YAML frontmatter
   declaring `paths:`. At least one must use a `**` glob that spans
   directories — that's the case where rules beat a directory `CLAUDE.md`.
4. **At least one project-scoped slash command** in `.claude/commands/`.
5. **A skill** at `.claude/skills/<name>/SKILL.md`. Across your skills, use all
   three of `context: fork`, `allowed-tools`, and `argument-hint`.
6. **A `.mcp.json`** with at least one server, authenticated through `${VAR}`
   expansion rather than a literal token.

## Questions to answer for yourself as you go

The linter checks structure. It cannot check whether you understand *why*, so:

- Why does putting the team's standards in `~/.claude/CLAUDE.md` fail, and what
  is the symptom the new engineer reports?
- When would you reach for a directory-level `CLAUDE.md` instead of a
  path-scoped rule — and when is that the wrong call?
- `context: fork` and `allowed-tools` sound similar. One isolates context, the
  other restricts capability. Which stops a skill deleting a file?
- Your teammate's experimental MCP server broke your session. Where should
  theirs have lived?
- Which command tells you which memory files actually loaded?

A worked example lives in `../solutions/d3_config_workspace/`. Build yours
first — the recall is the point.
