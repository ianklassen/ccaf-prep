"""Grades a Claude Code configuration tree against the D3 objectives.

Used by the d3_config drill. You build the tree by hand; this reads it
back and tells you which requirements it satisfies. Nothing here talks to
Claude Code — it inspects files, so it is fast and free to re-run.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

SECRET_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{16,}"),
    re.compile(r"sk-[A-Za-z0-9\-]{16,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
]


@dataclass
class Check:
    id: str
    objective: str
    passed: bool
    detail: str


def _frontmatter(path: Path) -> dict | None:
    """Parse leading YAML frontmatter. Returns None when absent."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    block = text[3:end]
    try:
        import yaml
        data = yaml.safe_load(block)
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def lint(root: Path) -> list[Check]:
    root = Path(root)
    checks: list[Check] = []

    def add(cid, obj, passed, detail):
        checks.append(Check(cid, obj, passed, detail))

    # ---- 3.1 project-level CLAUDE.md -----------------------------------
    candidates = [root / "CLAUDE.md", root / ".claude" / "CLAUDE.md"]
    claude_md = next((p for p in candidates if p.is_file()), None)
    add("project-claude-md", "3.1", claude_md is not None,
        f"found {claude_md.relative_to(root)}" if claude_md
        else "no CLAUDE.md at the project root or in .claude/ — team-wide standards "
             "belong in version control, not ~/.claude/CLAUDE.md")

    # ---- 3.1 @import modularity ----------------------------------------
    if claude_md:
        body = claude_md.read_text(encoding="utf-8", errors="replace")
        imports = re.findall(r"^\s*@([^\s]+)", body, re.M)
        resolved = [i for i in imports if (claude_md.parent / i).is_file() or (root / i).is_file()]
        add("claude-md-imports", "3.1", bool(resolved),
            f"@import resolves to {len(resolved)} existing file(s): {', '.join(resolved[:3])}"
            if resolved else
            "no resolvable @import — split standards into separate files and reference "
            "them so CLAUDE.md stays modular")
        add("claude-md-size", "3.1", len(body.splitlines()) <= 200,
            f"{len(body.splitlines())} lines"
            + ("" if len(body.splitlines()) <= 200
               else " — this is always-loaded context; move topic detail into .claude/rules/"))
    else:
        add("claude-md-imports", "3.1", False, "skipped: no CLAUDE.md")
        add("claude-md-size", "3.1", False, "skipped: no CLAUDE.md")

    # ---- 3.3 path-scoped rules -----------------------------------------
    rules_dir = root / ".claude" / "rules"
    rule_files = sorted(rules_dir.glob("*.md")) if rules_dir.is_dir() else []
    add("rules-exist", "3.3", len(rule_files) >= 2,
        f"{len(rule_files)} rule file(s) in .claude/rules/"
        if rule_files else "no .claude/rules/*.md — topic-specific rules go here")

    scoped, globbed = [], []
    for rf in rule_files:
        fm = _frontmatter(rf)
        paths = (fm or {}).get("paths")
        if isinstance(paths, str):
            paths = [paths]
        if paths:
            scoped.append(rf.name)
            if any("**" in p for p in paths):
                globbed.append(rf.name)

    add("rules-path-scoped", "3.3", len(scoped) >= 2,
        f"{len(scoped)} rule file(s) carry a paths: frontmatter list"
        if scoped else "rules present but none declare paths: in YAML frontmatter — "
                       "without it they are not conditionally loaded")
    add("rules-cross-directory-glob", "3.3", bool(globbed),
        f"cross-directory glob in {', '.join(globbed[:2])}"
        if globbed else "no ** glob — the case rules beat directory CLAUDE.md files is "
                        "conventions spanning directories, e.g. paths: [\"**/*.test.tsx\"]")

    # ---- 3.2 project-scoped slash command ------------------------------
    cmd_dir = root / ".claude" / "commands"
    cmds = sorted(cmd_dir.glob("*.md")) if cmd_dir.is_dir() else []
    add("commands-project-scoped", "3.2", bool(cmds),
        f"{len(cmds)} command(s): {', '.join(c.stem for c in cmds[:3])}"
        if cmds else "no .claude/commands/*.md — project-scoped commands ship with the repo; "
                     "~/.claude/commands/ is personal and is not shared")

    # ---- 3.2 skill frontmatter -----------------------------------------
    skills_dir = root / ".claude" / "skills"
    skill_files = sorted(skills_dir.glob("*/SKILL.md")) if skills_dir.is_dir() else []
    add("skill-exists", "3.2", bool(skill_files),
        f"{len(skill_files)} skill(s)" if skill_files
        else "no .claude/skills/<name>/SKILL.md")

    has_fork = has_tools = has_hint = None
    for sf in skill_files:
        fm = _frontmatter(sf) or {}
        if str(fm.get("context", "")).strip() == "fork":
            has_fork = has_fork or sf
        if fm.get("allowed-tools"):
            has_tools = has_tools or sf
        if fm.get("argument-hint"):
            has_hint = has_hint or sf

    add("skill-context-fork", "3.2", has_fork is not None,
        f"context: fork in {has_fork.parent.name}" if has_fork
        else "no skill sets context: fork — use it for verbose or exploratory skills so "
             "their output does not pollute the main conversation")
    add("skill-allowed-tools", "3.2", has_tools is not None,
        f"allowed-tools in {has_tools.parent.name}" if has_tools
        else "no skill restricts allowed-tools — this is the permission control; "
             "context: fork isolates context, not capability")
    add("skill-argument-hint", "3.2", has_hint is not None,
        f"argument-hint in {has_hint.parent.name}" if has_hint
        else "no skill sets argument-hint to prompt for required parameters")

    # ---- 2.4 MCP configuration -----------------------------------------
    mcp = root / ".mcp.json"
    if not mcp.is_file():
        add("mcp-project-scoped", "2.4", False,
            "no .mcp.json — shared team servers are project-scoped; ~/.claude.json is personal")
        add("mcp-env-expansion", "2.4", False, "skipped: no .mcp.json")
        add("mcp-no-hardcoded-secrets", "2.4", False, "skipped: no .mcp.json")
    else:
        raw = mcp.read_text(encoding="utf-8", errors="replace")
        try:
            data = json.loads(raw)
            servers = data.get("mcpServers", data)
            n = len(servers) if isinstance(servers, dict) else 0
            add("mcp-project-scoped", "2.4", n >= 1, f"{n} server(s) configured")
        except json.JSONDecodeError as exc:
            add("mcp-project-scoped", "2.4", False, f".mcp.json is not valid JSON: {exc}")

        add("mcp-env-expansion", "2.4", "${" in raw,
            "uses ${VAR} expansion" if "${" in raw
            else "no ${VAR} expansion — credentials must not be literals in a committed file")

        leaked = [p.pattern for p in SECRET_PATTERNS if p.search(raw)]
        add("mcp-no-hardcoded-secrets", "2.4", not leaked,
            "no credential-shaped literals found" if not leaked
            else f"possible hardcoded credential matching {leaked[0]}")

    return checks


def format_report(checks: list[Check]) -> str:
    passed = sum(c.passed for c in checks)
    lines = [f"{passed}/{len(checks)} checks passing", ""]
    for c in checks:
        mark = "PASS" if c.passed else "FAIL"
        lines.append(f"  [{mark}] {c.id}  (obj {c.objective})")
        lines.append(f"         {c.detail}")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "d3_config" / "workspace"
    if not target.is_dir():
        print(f"no such directory: {target}")
        raise SystemExit(2)
    result = lint(target)
    print(format_report(result))
    raise SystemExit(0 if all(c.passed for c in result) else 1)
