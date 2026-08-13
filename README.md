# CCAR-F Prep

Personal practice repo for the **Claude Certified Architect – Foundations**
exam. The exam code is **CCAR-F**.

Built against the official Exam Guide, v1.0, effective July 2026.
Not affiliated with or endorsed by Anthropic — a personal study aid.

## Exam at a glance

| | |
|---|---|
| Exam code | CCAR-F |
| Items | 60 — multiple-choice and multiple-response; each item states how many to select |
| Structure | 4 scenarios drawn from a bank of 6 |
| Time | 120 minutes |
| Passing score | 720 scaled, on a 100–1,000 scale |
| Fee | $125 USD |
| Validity | 12 months, then a free non-proctored renewal assessment |
| Delivery | Proctored, via Pearson VUE (online or test centre) |

Eligibility is gated to people at organisations in the Claude Partner Network;
registration runs through the Anthropic Partner Academy.

### Domain weights

| # | Domain | Weight |
|---|---|---|
| 1 | Agentic Architecture & Orchestration | 27% |
| 2 | Tool Design & MCP Integration | 18% |
| 3 | Claude Code Configuration & Workflows | 20% |
| 4 | Prompt Engineering & Structured Output | 20% |
| 5 | Context Management & Reliability | 15% |

### The six scenarios

Four are drawn at random on exam day.

| | Scenario | Primary domains |
|---|---|---|
| S1 | Customer Support Resolution Agent | 1, 2, 5 |
| S2 | Code Generation with Claude Code | 3, 5 |
| S3 | Multi-Agent Research System | 1, 2, 5 |
| S4 | Developer Productivity with Claude | 2, 3, 1 |
| S5 | Claude Code for Continuous Integration | 3, 4 |
| S6 | Structured Data Extraction | 4, 5 |

## What's here

### [`drills/`](drills/) — implementation practice, graded offline

151 tests across nine code drills plus a set of written decision drills. Every
one of the exam's 30 task statements maps to something here; 16 are fully
machine-graded and 2 more partly so. The coverage table is in
[`drills/README.md`](drills/README.md).

```bash
pip install -r drills/requirements.txt
cd drills && pytest -q
```

Each drill starts as `NotImplementedError` with the requirements in the
docstring — all tests failing on a fresh checkout is the starting line, not a
problem. No API key needed. Two mock harnesses carry the load: one scripts
model turns so tests can assert on `stop_reason` handling, the other scripts
subagents so tests can assert on orchestration — how many turns the spawns took,
which scopes each agent got, what was actually in the synthesis prompt. Because
a mocked subagent only ever sees its prompt string, a coordinator that forgets
to pass findings forward fails on the output, not on a style check. The Claude
Code config drill is graded by a linter that reads back a `.claude/` tree you
build by hand.

### [`docs/`](docs/) — practice quiz

104 original scenario-based questions, every one tagged to a domain, a
scenario, and a specific task statement.

- **Practice mode** — filter by domain or scenario, immediate explanation
- **Full exam mode** — 4 scenarios drawn from 6, 60 items apportioned to the
  published weights (16/11/12/12/9), 120-minute countdown, no feedback until
  you finish
- Results break down **by task statement**, so a session tells you which of the
  30 objectives to go back to rather than just a percentage
- History is kept in `localStorage`; the exam draw prefers objectives you've
  scored worst on

Open [`docs/index.html`](docs/index.html) locally, or publish it — see below.

> On scoring: the app reports raw percent correct. The real exam reports a
> scaled score equated across forms, so percent is not convertible to a scaled
> score. Treat it as a signal, not a prediction.

### [`exercises/`](exercises/) — the guide's four suggested projects

Open-ended build exercises, scaffolded with starter code and TODOs. Broader
than the drills and not self-grading.

## Editing the question bank

Questions live in [`data/`](data/) as JSON, one file per scenario, and are
compiled into the single-file quiz app:

```bash
python3 tools/build.py
```

The build validates every question against [`data/blueprint.json`](data/blueprint.json)
before writing — unknown domain, task statement mismatched to its domain, wrong
answer count for a multi-response item, or an objective with no coverage all
fail the build rather than shipping quietly. It also prints the current domain
distribution against the blueprint.

To add a question, append to the relevant `data/questions_s*.json` and rebuild.

```json
{
  "id": "s1-15", "scenario": "S1", "domain": "D1", "task": "1.4", "select": 1,
  "text": "...",
  "options": ["...", "...", "...", "..."],
  "correct": [0],
  "explanation": "Why the right answer is right, and why each plausible distractor isn't."
}
```

`select` is how many responses the item asks for; `correct` holds that many
zero-based indices.

### On the scenario draw

No 4-of-6 scenario subset can supply 60 items at the blueprint weights on its
own — Domain 4 only appears as a primary domain in S5 and S6, so drawing S1–S4
would yield zero D4 items against a 20% target. The app resolves this by
treating domain weighting as authoritative, since that is what the score
depends on: it prefers items from the four drawn scenarios and backfills from
the rest of the bank when a domain runs short, then tells you how many items
were backfilled. Typically 2–12 of the 60.

## Publishing to GitHub Pages

Settings → Pages → Deploy from a branch → `main`, folder `/docs`. The quiz is a
single self-contained file, so no Actions build step is needed.

## Applying this to an existing clone

`apply.sh` does the mechanical parts — branch, file sync, the filename fix — and
verifies the result. It never commits, pushes, rewrites history, or changes
GitHub settings; those are printed for you to run.

Extract the bundle somewhere **outside** your clone — `~/Downloads` is fine.
The two directory names differ by one letter (`ccar-f-prep` is this bundle,
`ccaf-prep` is your clone), so keep them apart rather than nested.

```bash
cd ~/Downloads && unzip ccar-f-prep.zip && cd ccar-f-prep
chmod +x apply.sh
./apply.sh --target ~/code/ccaf-prep --dry-run   # see the plan
./apply.sh --target ~/code/ccaf-prep             # apply it
```

Safe to re-run. It refuses on a dirty working tree, works on a branch rather
than `main`, and preserves any drill module you've started implementing plus
anything you've built in `drills/d3_config/workspace/` — re-running to pick up
new questions won't cost you your work. `--reset-drills` discards it
deliberately if that's what you want.

## Renaming the repo

The repo is currently `ccaf-prep`; the exam code is `CCAR-F`.

```bash
gh repo rename ccar-f-prep
git remote set-url origin https://github.com/ianklassen/ccar-f-prep.git
```

GitHub redirects the old URL, so existing clones and links keep working.

## Source material

Built from the official CCAR-F Exam Guide, v1.0. The questions in `data/` are
original: written against the guide's published task statements, not copied
from it. The guide's own sample questions are Anthropic's copyrighted content
and are deliberately not reproduced here.
