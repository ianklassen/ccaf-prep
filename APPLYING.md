# Applying this to `ianklassen/ccaf-prep`

Three things to fix, in rough order of urgency.

## 1. Remove the copied sample questions

`docs/index.html` currently carries questions `g1`–`g12`, which are the twelve
sample questions from the official exam guide, reproduced verbatim in a public
repo. Those are Anthropic's copyrighted content. The new `docs/index.html`
replaces them entirely with 104 original items, so this resolves itself when
you drop the new file in — but the old ones stay in your git history.

If you want them gone from history rather than just from `HEAD`, the repo is
small and young enough that a fresh initial commit is simpler than a filter:

```bash
git checkout --orphan clean && git add -A && git commit -m "CCAR-F prep"
git branch -D main && git branch -m main && git push -f origin main
```

Fine for a personal repo with no forks or open PRs. Skip it if you'd rather not
rewrite history.

## 2. Copy in the new files

The fast path is `./apply.sh --target /path/to/your/clone` (add `--dry-run`
first to see the plan). It handles this step and step 3, then verifies. The
manual version follows if you'd rather do it by hand.

```
README.md                 replaces the existing one
APPLYING.md               this file — delete once you're done
data/                     new: blueprint + question bank, 8 files
tools/build.py            new: validating build script
tools/template.html       new: app template
docs/index.html           replaces the existing one (generated from data/)
drills/                   new: 9 code drills, decision drills, solutions
```

`exercises/` is unchanged and stays as it is.

Then verify:

```bash
python3 tools/build.py                 # rebuild + validate the bank
pip install -r drills/requirements.txt
cd drills && pytest -q                 # expect: 151 failed  (that's the start line)
```

## 3. Fix the filename with a leading space

`exercises/04-multi-agent-research/ README.md` starts with a space, so GitHub
doesn't render it as the folder README — that exercise looks empty when you
click through from the root table.

```bash
git mv "exercises/04-multi-agent-research/ README.md" \
       "exercises/04-multi-agent-research/README.md"
```

## 4. Naming

Every in-repo reference is now `CCAR-F`. The repo name is the last piece:

```bash
gh repo rename ccar-f-prep
git remote set-url origin https://github.com/ianklassen/ccar-f-prep.git
```

## 5. Turn on Pages

Settings → Pages → Deploy from a branch → `main`, `/docs`. Both
`ianklassen.github.io/ccaf-prep/` and `.../ccar-f-prep/` currently 404, so this
has never been enabled.

---

## Things worth knowing about the new quiz app

**The scenario draw doesn't work the way the old README claimed.** Domain 4 is
only a primary domain in S5 and S6, so a draw of S1–S4 has no D4 items to give
you against a 20% target. The app treats domain weighting as authoritative
(it's what the score depends on), prefers items from the four drawn scenarios,
and backfills from the rest of the bank — then reports how many items it had to
backfill. Usually 2–12 out of 60.

**Exam mode hides everything until you finish** — no explanations and no
correct-answer highlighting. The old build hid the explanation but still
colour-coded the right answer, which leaks feedback a closed-book exam doesn't
give you.

**The per-objective breakdown is the useful output.** A domain percentage tells
you to study Domain 3; `3.3 — path-specific rules, 0/2` tells you what to
actually go and do. Weak objectives accumulate across sessions and the exam
draw prefers them.

**Multi-response items are supported.** The real exam has some and states how
many to select; `select: 2` items render a Submit button and require exactly
that many picks. There are only a couple in the bank so far — worth adding more.

## Gaps you may want to close

- **Objective 5.3 has one item.** Everything else has two or more. `tools/build.py`
  prints thin objectives on every build.
- **Only two multi-response items.** Under-represented against the real format.
- **Domain 1 sits at 24% of the bank against a 27% target.** The draw corrects
  for this, but more D1 items would mean less repetition across sessions.
- **16 of the 30 objectives are fully machine-graded**, 2 partly (2.3, 5.2).
  The remaining 12 split two ways:
  - **Genuinely unmechanisable** — 1.6, 1.7, 2.5, 3.4, 3.5, 4.5, 4.6, 5.5.
    There is no artefact to lint for "plan mode was the right call". These are
    the written decision drills, with an answer key.
  - **Could be graded, currently aren't** — 2.1, 3.6, 4.1, 4.2. They lean on
    exercises 01–03, which have no tests. The two most tractable: a
    tool-description linter for 2.1 (checking descriptions declare input
    formats, example queries, and explicit boundaries against similar tools),
    and a CI drill for 3.6 asserting on `-p`, `--output-format json` with
    `--json-schema`, and prior-findings context on re-runs.
