#!/usr/bin/env python3
"""Build docs/index.html from data/*.json and tools/template.html.

Run from the repo root:  python3 tools/build.py

Validates the bank against the blueprint before writing, so a malformed
question fails the build instead of silently shipping.
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "docs" / "index.html"


def load():
    blueprint = json.loads((DATA / "blueprint.json").read_text())
    questions = []
    for path in sorted(DATA.glob("questions_*.json")):
        questions.extend(json.loads(path.read_text()))
    return blueprint, questions


def validate(bp, qs):
    errs = []
    seen = set()
    for q in qs:
        qid = q.get("id", "<no id>")
        if qid in seen:
            errs.append(f"{qid}: duplicate id")
        seen.add(qid)
        if q.get("domain") not in bp["domains"]:
            errs.append(f"{qid}: unknown domain {q.get('domain')}")
        if q.get("scenario") not in bp["scenarios"]:
            errs.append(f"{qid}: unknown scenario {q.get('scenario')}")
        task = q.get("task")
        if task not in bp["tasks"]:
            errs.append(f"{qid}: unknown task {task}")
        elif bp["tasks"][task]["domain"] != q["domain"]:
            errs.append(f"{qid}: task {task} belongs to {bp['tasks'][task]['domain']}, not {q['domain']}")
        opts = q.get("options", [])
        if len(opts) != 4:
            errs.append(f"{qid}: expected 4 options, got {len(opts)}")
        correct = q.get("correct", [])
        if len(correct) != q.get("select"):
            errs.append(f"{qid}: select={q.get('select')} but {len(correct)} correct answers")
        if any(not isinstance(c, int) or not 0 <= c < len(opts) for c in correct):
            errs.append(f"{qid}: correct index out of range")
        if len(q.get("explanation", "")) < 40:
            errs.append(f"{qid}: explanation missing or too short")
    uncovered = sorted(set(bp["tasks"]) - {q.get("task") for q in qs})
    if uncovered:
        errs.append(f"task statements with no questions: {', '.join(uncovered)}")
    return errs


def report(bp, qs):
    total = len(qs)
    print(f"{total} questions")
    dom = Counter(q["domain"] for q in qs)
    for d, meta in bp["domains"].items():
        share = dom[d] / total * 100
        print(f"  {d} {dom[d]:>3}  {share:>4.0f}%  (blueprint {meta['weight']}%)")
    scen = Counter(q["scenario"] for q in qs)
    print("  scenarios: " + ", ".join(f"{s}={scen[s]}" for s in sorted(scen)))
    thin = [t for t, c in Counter(q["task"] for q in qs).items() if c < 2]
    if thin:
        print(f"  thin objectives (<2 items): {', '.join(sorted(thin))}")


def main():
    bp, qs = load()
    errs = validate(bp, qs)
    if errs:
        print("BUILD FAILED", file=sys.stderr)
        for e in errs:
            print("  " + e, file=sys.stderr)
        return 1
    report(bp, qs)
    tpl = (ROOT / "tools" / "template.html").read_text()
    html = tpl.replace("/*__BLUEPRINT__*/", json.dumps(bp, separators=(",", ":")))
    html = html.replace("/*__QUESTIONS__*/", json.dumps(qs, separators=(",", ":")))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html)
    print(f"\nwrote {OUT.relative_to(ROOT)} ({len(html):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
