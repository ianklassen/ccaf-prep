# Exercise 4 — Multi-Agent Research Pipeline

**Domains reinforced:** 1 (Agentic Architecture & Orchestration) · 2 (Tool Design & MCP Integration) · 5 (Context Management & Reliability)

## Objective

Practice coordinator-subagent orchestration, explicit context passing, error propagation, and
provenance-preserving synthesis — the shape of the Multi-Agent Research System scenario
(Scenario 3) on the exam.

## A note on the SDK surface

This scaffold writes the *pattern* in plain Python rather than assuming exact Agent SDK method
names, since those change between versions. If you have the Claude Agent SDK installed, the
concepts map directly: `coordinator.py`'s manual "spawn a subagent with explicit context" function
is standing in for the SDK's `Task` tool / `AgentDefinition` mechanism. Check current docs for the
real call signatures before treating anything here as exact syntax — the point is to internalize
*when* and *why*, which transfers regardless of the exact API.

## What's here

- `coordinator.py` — a coordinator that decomposes a research topic into subtopics, spawns
  subagents (stubbed), and synthesizes their findings. TODOs mark where the exam's specific
  failure modes live.
- `subagents.py` — stub `web_search_agent` and `document_analysis_agent` functions that return
  structured findings (claim, evidence excerpt, source, publication date) rather than raw prose.
- `error_propagation.py` — a simulated subagent timeout and the structured error context that
  should flow back to the coordinator.

## Steps

1. In `coordinator.py`, write `decompose_topic()`. Deliberately test it against a broad topic
   (the exam's own example: "impact of AI on creative industries") and check whether your
   decomposition covers all the topic's natural sub-domains or narrows prematurely — this is
   sample Question 7's exact failure mode.
2. Implement `spawn_subagents_parallel()` so multiple subagent "calls" are issued in one batch
   rather than sequentially. In a real Agent SDK session this is multiple `Task` tool calls in a
   single coordinator response (Task 1.3).
3. In `subagents.py`, make each subagent return structured findings — `claim`, `evidence_excerpt`,
   `source`, `publication_date` — not just a paragraph. Confirm `synthesize()` in `coordinator.py`
   preserves that structure rather than collapsing it into unattributed prose (Task 5.6).
4. In `error_propagation.py`, simulate one subagent timing out. Confirm the coordinator receives
   structured error context (failure type, attempted query, partial results) rather than a
   generic failure string, and that it proceeds with partial results and annotates coverage gaps
   rather than terminating the whole pipeline or silently suppressing the error (Task 5.3).
5. Feed `synthesize()` two findings with conflicting statistics from different sources. Confirm
   the output preserves both values with attribution rather than picking one arbitrarily
   (Task 5.6).

## Self-check

- [ ] Decomposition of a broad topic covers its natural sub-domains, not just the first ones that
      come to mind
- [ ] Subagent spawn calls are batched in parallel, not issued one at a time across turns
- [ ] Findings carry claim + evidence + source + date as structured fields, not prose
- [ ] A simulated timeout produces structured error context, not a generic failure
- [ ] The pipeline proceeds with partial results and annotates the gap, rather than terminating
      entirely on one subagent failure
- [ ] Conflicting source statistics are preserved with attribution, not silently resolved to one
      value
