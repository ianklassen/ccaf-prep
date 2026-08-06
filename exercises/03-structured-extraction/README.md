# Exercise 3 — Structured Data Extraction Pipeline

**Domains reinforced:** 4 (Prompt Engineering & Structured Output) · 5 (Context Management & Reliability)

## Objective

Practice JSON schema design, `tool_use` for guaranteed structured output, validation-retry loops,
and batch processing decisions — the shape of the Structured Data Extraction scenario
(Scenario 6) on the exam.

## What's here

- `schema.py` — an extraction tool schema with required/optional/nullable fields and an
  `"other"` + detail-string enum pattern (TODO markers where you fill in the design)
- `extract.py` — stub using `tool_use` and `tool_choice`, with a validation-retry loop skeleton
- `sample_docs/` — three short documents in deliberately varied formats (inline citations vs. a
  bibliography, a table vs. narrative prose) to test extraction robustness
- `validate.py` — semantic validation stub (schema syntax is guaranteed by `tool_use`; semantic
  correctness — like line items summing to a total — is not, per Task 4.3)

## Steps

1. In `schema.py`, design the extraction schema. Make at least one field nullable (for
   information that may not exist in a given source) and one an enum with an `"other"` + detail
   pattern. Required fields should be genuinely always-present; don't mark something required
   just because it's usually there.
2. In `extract.py`, implement the `tool_use` call. Decide when to use `tool_choice: "auto"` vs.
   `"any"` vs. a forced tool name — the exam tests this distinction directly (Task 4.3).
3. Run extraction against all three files in `sample_docs/`. Confirm the model returns `null`
   for genuinely absent fields rather than fabricating a plausible-looking value.
4. In `validate.py`, implement a semantic check (e.g. do extracted line items sum to the stated
   total?). On failure, implement the retry-with-error-feedback pattern: send the original
   document, the failed extraction, and the specific validation error back to the model
   (Task 4.4). Note which failures retry successfully vs. which won't (information genuinely
   absent from the source can't be fixed by retrying).
5. Add 2-4 few-shot examples to your prompt for one ambiguous case (e.g. inline citation vs.
   bibliography formatting) and re-run to confirm improved consistency (Task 4.2).
6. Sketch out (in comments, doesn't need to run) how you'd batch this across 100 documents using
   the Message Batches API — remember: no mid-request tool calling, `custom_id` for correlating
   failures, and it's only appropriate for latency-tolerant workloads (Task 4.5).

## Self-check

- [ ] Schema has at least one nullable field and one `"other"` + detail enum
- [ ] Can state from memory the difference between `tool_choice: "auto"`, `"any"`, and forced
- [ ] Extraction returns `null`, not a fabricated value, when a field is genuinely absent
- [ ] Validation-retry loop distinguishes "will retry succeed" (format/structural) from "won't"
      (information absent from source)
- [ ] Can explain in one sentence why the Batch API wouldn't work for a blocking pre-merge check
