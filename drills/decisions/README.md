# Decision drills

Some objectives are pure judgment — there is no artefact to lint. These are
the calls the exam actually tests, phrased as things you'd have to defend in a
design review.

Write your answer down before opening `ANSWERS.md`. Writing is the drill;
recognising the right answer in a list is a much weaker signal than producing
it cold.

Each one asks for two things: **the call**, and **the reason the obvious
alternative is wrong**. The second is where the exam lives — most distractors
are defensible-sounding approaches that solve a different problem.

---

## 1 · Plan mode or direct execution — objective 3.4

For each, decide and say why in one sentence:

- **1a.** A stack trace points at one function; a null check fixes it.
- **1b.** Splitting a monolith into services; dozens of files; service
  boundaries are undecided.
- **1c.** Migrating an HTTP client across 45 files. Two viable strategies with
  different retry implications, then a large but mechanical edit.
- **1d.** Adding a date-range validation conditional to one endpoint handler.
- **1e.** Choosing between two integration approaches that need different
  infrastructure.

Then: **1f.** Which of the above involves a *verbose discovery phase* where you
would delegate to the Explore subagent, and what specifically does that buy you?

---

## 2 · Decomposition strategy — objective 1.6

Pick prompt chaining (fixed sequential passes) or dynamic decomposition
(subtasks generated from what you find), and justify:

- **2a.** Reviewing every PR for security, performance, and style. Same aspects
  every time.
- **2b.** "Add comprehensive tests to this legacy service." No coverage
  baseline, unknown dependency structure.
- **2c.** A 14-file PR where single-pass review gives uneven depth and
  contradicts itself across files.

**2d.** In 2c, what does the *second* pass do that the per-file passes cannot?

---

## 3 · Session strategy — objective 1.7

`--resume`, `fork_session`, or start fresh with an injected summary?

- **3a.** Continuing yesterday's investigation; nothing has changed.
- **3b.** Continuing yesterday's investigation; four analyzed files were
  refactored overnight.
- **3c.** Resuming a week-old session where most tool results are stale.
- **3d.** Comparing two refactoring strategies from a shared analysis baseline.

**3e.** For 3b, what must you actually say when you resume, and what goes wrong
if you don't?

---

## 4 · Batch or synchronous — objective 4.5

- **4a.** A pre-merge check developers wait on.
- **4b.** A weekly architecture audit read on Monday morning.
- **4c.** Nightly test generation across the repo.
- **4d.** An agent that needs to call tools and act on the results mid-request.

**4e.** Documents must be processed within 30 hours of arrival. Batch takes up
to 24. How often do you submit, and show the arithmetic.

**4f.** 400 documents submitted; nine failed for exceeding the context limit.
Exactly what do you resubmit, how do you identify them, and what do you change?

---

## 5 · Review architecture — objective 4.6

- **5a.** The session that generated the code also reviews it and approves
  everything. Name the mechanism causing this and the fix.
- **5b.** You have limited senior-reviewer time. What should the review pass
  emit so you can route only the uncertain findings to a human?
- **5c.** Someone proposes running the review three times and reporting only
  findings that appear twice. What does this cost you?

---

## 6 · Built-in tool selection — objective 2.5

Name the tool and say why in a clause:

- **6a.** Every call site of `reconcileLedger`.
- **6b.** Every `*.test.tsx` in the repo.
- **6c.** `Edit` fails — the anchor text appears six times.
- **6d.** Understanding auth in a 4,000-file codebase you've never seen.
- **6e.** A utility re-exported through three wrappers under different names.

---

## 7 · Escalation calibration — objective 5.2

Escalate now, or resolve?

- **7a.** "Put me through to a person."
- **7b.** Customer is plainly furious; the issue is a standard damage
  replacement with photo evidence.
- **7c.** Customer wants a competitor price match. Policy addresses own-site
  adjustments only and is silent on competitors.
- **7d.** `get_customer` returns three matches for the stated name.
- **7e.** The agent reports 4/10 confidence.

**7f.** Two of the above are unreliable escalation signals in general. Which,
and what makes them unreliable?

---

## 8 · Confidence and human review — objective 5.5

- **8a.** Extraction is 97% accurate overall and leadership wants review
  dropped. What do you measure first?
- **8b.** You've automated the high-confidence tier. How do you know next month
  whether it's still safe?
- **8c.** You want a 0.8 auto-approve threshold. How do you establish that 0.8
  is the right number?

---

## 9 · Iterative refinement — objective 3.5

- **9a.** Three attempts at "normalize messy customer names" each handled a
  different subset. Your prose hasn't changed. What do you change?
- **9b.** You're specifying a caching layer in a subsystem you don't know. What
  technique surfaces the decisions you haven't thought of?
- **9c.** A review surfaces four issues: two independent typos, and two that
  interact (retry policy affects timeout config). How do you feed them back?

---

## 10 · Where does it go — objectives 3.1, 3.2, 2.4

One line each, naming the exact path:

- **10a.** A `/review` command every developer should get on clone.
- **10b.** Your personal variant of a shared skill.
- **10c.** Conventions for test files scattered across the tree.
- **10d.** The team's shared GitHub MCP server plus its token.
- **10e.** An unstable MCP server only you are trialling.
- **10f.** Standards too long to sit in an always-loaded file.
