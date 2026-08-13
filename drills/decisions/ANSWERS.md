# Decision drills — answer key

Write yours first.

---

## 1 · Plan mode or direct execution

- **1a.** Direct. Scope is clear, one file, one approach. Plan mode's overhead
  buys nothing when there is no decision to make.
- **1b.** Plan mode. Large-scale change, architectural decisions, many valid
  approaches — the canonical case.
- **1c.** Plan mode for the strategy question, then direct execution for the 45
  mechanical edits. Combining the two is the intended pattern, not a compromise.
- **1d.** Direct. Well-understood, clearly scoped.
- **1e.** Plan mode. Competing approaches with different infrastructure
  implications is an architectural decision.
- **1f.** 1b and 1c. Delegating discovery to the Explore subagent isolates the
  verbose traversal output and returns a summary, so the main conversation
  doesn't fill with directory listings before you reach the phase that needs
  the context.

**Wrong-alternative check:** "start direct and switch to plan mode if it gets
complicated" fails because the complexity is stated in the requirements up
front — it isn't something that might emerge later.

---

## 2 · Decomposition strategy

- **2a.** Prompt chaining. The aspects are known and identical every run.
- **2b.** Dynamic. Priorities depend on what the structure mapping turns up;
  a fixed pipeline would impose an order before you know what matters.
- **2c.** Prompt chaining — per-file passes for local issues plus a separate
  cross-file integration pass.
- **2d.** Data flow *between* files. Per-file passes are blind to it by
  construction; that's the whole reason the integration pass exists.

**Wrong-alternative check:** a larger context window doesn't fix 2c. Uneven
depth and self-contradiction across files are attention dilution, not capacity.

---

## 3 · Session strategy

- **3a.** `--resume` the named session.
- **3b.** `--resume`, *and tell it which four files changed*.
- **3c.** Start fresh with a structured summary. Stale tool results stay in a
  resumed context and keep influencing reasoning.
- **3d.** `fork_session` — independent branches off a shared baseline.
- **3e.** Name the four files explicitly so it re-analyzes those targets. Skip
  that and it keeps reasoning from file contents it has no way to know are
  stale — and it will sound just as confident.

---

## 4 · Batch or synchronous

- **4a.** Synchronous. Blocking workflow; batch has no latency SLA.
- **4b.** Batch. Latency-tolerant, 50% cheaper.
- **4c.** Batch. Overnight, non-blocking.
- **4d.** Synchronous. The batch API doesn't support multi-turn tool calling
  within a request — you can't execute a tool mid-request and feed the result
  back.
- **4e.** Every 4 hours. A document can arrive just after a submission, so
  worst case is a full interval of queue wait plus up to 24 hours of
  processing: 4 + 24 = 28, inside the SLA. A 6-hour cadence gives exactly 30
  and leaves no margin at all.
- **4f.** Only the nine, identified by `custom_id`, chunked to fit. Resubmitting
  all 400 pays for 391 successful analyses twice. Raising `max_tokens` doesn't
  help — that's an output limit, and the failure was on input.

---

## 5 · Review architecture

- **5a.** The generating session retains its own reasoning context and is
  unlikely to question decisions it just made. Fix: an independent instance
  with no generation context. Instructing it to "review adversarially" or
  turning on extended thinking both leave the review inside the context that
  is the problem.
- **5b.** Self-reported confidence per finding, used to route low-confidence
  items to a human. Per finding, not one score for the review.
- **5c.** Consensus voting suppresses real bugs. Genuine issues are often caught
  intermittently, and requiring two of three runs to agree discards exactly
  those.

---

## 6 · Built-in tool selection

- **6a.** Grep — searching file *contents* for a symbol.
- **6b.** Glob — matching file *paths* by pattern.
- **6c.** Read then Write. Edit needs a unique anchor; when none exists, that's
  the fallback.
- **6d.** Grep for entry points, then Read to follow imports and trace flow.
  Incremental, not read-everything-upfront.
- **6e.** Enumerate every exported name it's surfaced under, then search for
  each. Grepping the original name alone misses every aliased call site.

---

## 7 · Escalation calibration

- **7a.** Escalate immediately. An explicit request for a human is honoured
  without a preliminary investigation.
- **7b.** Resolve. Acknowledge the frustration and offer the fix; escalate only
  if they then ask for a person. Frustration is not complexity.
- **7c.** Escalate — policy gap. Silence on the specific request is a trigger.
- **7d.** Neither: ask for another identifier. Multiple matches call for
  clarification, not a heuristic pick and not an automatic escalation.
- **7e.** Don't escalate on that alone. Self-reported confidence is poorly
  calibrated — an agent that's wrong about hard cases is often confidently wrong.
- **7f.** Sentiment and self-reported confidence. Sentiment measures mood, not
  case difficulty; self-reported confidence is uncalibrated, and it fails worst
  exactly where you need it. Confidence is usable for *prioritising human
  attention*, not for autonomous escalation decisions.

---

## 8 · Confidence and human review

- **8a.** Break accuracy down by document type and by field. An aggregate can
  hide a segment performing far worse — 97% overall is compatible with 60% on
  one document type.
- **8b.** Stratified random sampling of the automated tier, reviewed on an
  ongoing basis. It's the only thing that measures the true error rate *and*
  surfaces error patterns you haven't seen before.
- **8c.** Calibrate against a labelled validation set, measuring actual accuracy
  at each confidence level. Raw model confidence isn't inherently calibrated,
  and setting the threshold from reviewer capacity sets it from staffing rather
  than risk.

---

## 9 · Iterative refinement

- **9a.** Give two or three concrete input/output pairs. More prose is more of
  what already failed; examples pin down what prose leaves underdetermined.
- **9b.** The interview pattern — have Claude ask *you* questions to surface
  considerations you haven't anticipated. Cache invalidation and failure modes
  are exactly the things you don't know you're missing.
- **9c.** The two interacting issues go together in one detailed message so the
  fixes are designed against each other. The two independent typos can be
  handled sequentially. Match the strategy to the problem type rather than
  applying one uniformly.

---

## 10 · Where does it go

- **10a.** `.claude/commands/review.md` — project-scoped, ships with the repo.
- **10b.** `~/.claude/skills/<different-name>/SKILL.md` — user-scoped, and
  renamed so it doesn't collide with the shared one.
- **10c.** `.claude/rules/testing.md` with `paths: ["**/*.test.tsx"]`. A
  directory `CLAUDE.md` is directory-bound and can't express "wherever they are".
- **10d.** Project `.mcp.json`, token via `${GITHUB_TOKEN}` expansion.
- **10e.** `~/.claude.json` — user-scoped. Tools from both scopes are
  discovered at connection time and available together.
- **10f.** Separate files pulled in with `@import` from `CLAUDE.md`, or split
  into `.claude/rules/` if they're topic-scoped.
