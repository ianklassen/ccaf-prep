# Exercise 1 — Multi-Tool Agent with Escalation Logic

**Domains reinforced:** 1 (Agentic Architecture & Orchestration) · 2 (Tool Design & MCP Integration) · 5 (Context Management & Reliability)

## Objective

Practice designing an agentic loop with tool integration, structured error handling, and
escalation patterns — the exact shape of the Customer Support Resolution Agent scenario
(Scenario 1) on the exam.

## What's here

- `tools.py` — four tool definitions (`get_customer`, `lookup_order`, `process_refund`,
  `escalate_to_human`) with deliberately similar-sounding descriptions for two of them, so you
  have to practice writing boundary language that disambiguates them (Task 2.1).
- `hooks.py` — a stub `PostToolUse`-style hook and a tool-call interception hook for enforcing a
  business rule (refunds over a threshold escalate instead of processing). TODOs mark where the
  enforcement logic goes.
- `agent_loop.py` — the agentic loop skeleton: send request → inspect `stop_reason` → execute
  tool or return. TODOs mark the two failure modes the exam explicitly calls out as anti-patterns
  (parsing assistant text as a completion signal, using an iteration cap as the *primary* stop
  condition instead of `stop_reason`).
- `test_scenarios.py` — multi-concern test messages (e.g. a customer asking about a return *and*
  a billing dispute in one message) to verify decomposition and synthesis.

## Steps

1. Fill in the four tool descriptions in `tools.py` so `get_customer` and `lookup_order` can't be
   confused by the model — include input formats, example queries, and an explicit "use this
   when / not when" line for each.
2. Implement the loop in `agent_loop.py`: continue on `stop_reason == "tool_use"`, stop on
   `"end_turn"`. Append tool results to conversation history before the next call.
3. In `tools.py`'s mock backends, return structured errors: `errorCategory`
   (`transient` / `validation` / `business` / `permission`), `isRetryable` boolean, and a
   human-readable message. Don't just return `"Operation failed"`.
4. In `hooks.py`, implement the programmatic prerequisite: block `process_refund` until
   `get_customer` has returned a verified customer ID in this session — this must be enforced in
   code, not just requested in the system prompt (Task 1.4/1.5).
5. Run `test_scenarios.py`'s multi-concern message through your loop and confirm the agent
   decomposes it into distinct issues, investigates each, and synthesizes one response.

## Self-check

- [ ] Two similar tools have descriptions specific enough that a cold read of just the
      descriptions tells you which one applies to "check my order #12345" vs. "what's my account
      status"
- [ ] The refund-threshold hook blocks the tool call in code — not just in the system prompt
- [ ] Errors returned by mock tools include a category and a retryable flag, not a generic string
- [ ] The loop terminates on `end_turn`, not on an iteration cap or on spotting assistant text
- [ ] A multi-concern test message produces a single synthesized response covering every concern

## Note on the Agent SDK

This scaffold uses plain Python and the Messages API directly rather than assuming a specific
Agent SDK version, since SDK method names change. If you have the Claude Agent SDK installed,
swap `agent_loop.py`'s manual loop for the SDK's built-in agentic loop and hook lifecycle — the
underlying pattern (inspect `stop_reason`, enforce via hooks not prompts) is identical either way.
