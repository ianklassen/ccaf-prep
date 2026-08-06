# CCAR-F Prep

Personal practice repo for the **Claude Certified Architect – Foundations** exam (CCAR-F).
60 items, 120 minutes, 4 of 6 scenarios drawn at random, pass = 720/1000.

Two things live here:

1. **[`exercises/`](exercises/)** — the four hands-on build exercises from the official exam guide,
   scaffolded with starter code, TODOs, and a checklist mapping each step back to the task
   statements it reinforces.
2. **[`docs/`](docs/)** — a self-contained practice quiz, deployed via GitHub Pages, covering all
   five domains with immediate feedback and a timed full-exam mode.

## Domain weights

| # | Domain | Weight |
|---|---|---|
| 1 | Agentic Architecture & Orchestration | 27% |
| 2 | Tool Design & MCP Integration | 18% |
| 3 | Claude Code Configuration & Workflows | 20% |
| 4 | Prompt Engineering & Structured Output | 20% |
| 5 | Context Management & Reliability | 15% |

## Exercises

| # | Exercise | Domains reinforced |
|---|---|---|
| 1 | [Multi-Tool Agent with Escalation Logic](exercises/01-multi-tool-agent/) | 1, 2, 5 |
| 2 | [Claude Code Team Workflow](exercises/02-claude-code-workflow/) | 3, 2 |
| 3 | [Structured Data Extraction Pipeline](exercises/03-structured-extraction/) | 4, 5 |
| 4 | [Multi-Agent Research Pipeline](exercises/04-multi-agent-research/) | 1, 2, 5 |

Each exercise folder has its own README with the objective, steps, and a self-check list.
None of these require a working backend — the point is to practice the *architectural decisions*
(tool boundaries, error structure, enforcement vs. prompting, context passing), not to ship
production code.

## Quiz app

Open [`docs/index.html`](docs/index.html) locally, or visit the GitHub Pages URL once this repo
is published (`https://<username>.github.io/ccar-f-prep/`).

- Filter practice by domain, or run a mixed session
- Immediate explanation after each answer
- Timed full-exam mode: 60 questions, 120-minute countdown, 4-of-6 scenario mix
- Scores and per-question history are saved locally in your browser (`localStorage`) —
  nothing leaves your machine

## Publishing this to GitHub Pages

```bash
cd ccar-f-prep
git init
git add .
git commit -m "Initial CCAR-F practice repo"
git branch -M main
git remote add origin https://github.com/<your-username>/ccar-f-prep.git
git push -u origin main
```

Then in the repo's **Settings → Pages**, set the source to **Deploy from a branch**,
branch `main`, folder `/docs`. GitHub Pages will build the quiz at
`https://<your-username>.github.io/ccar-f-prep/`.

(Following the single-file `docs/index.html` convention rather than a GitHub Actions build step,
since that path has been reliable for other Pages deployments.)

## Source material

The exercises and quiz are built from the official CCAR-F exam guide (v1.0, effective July 2026).
Not affiliated with or endorsed by Anthropic — a personal study aid only.
