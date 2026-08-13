# Drills

Implementation practice, graded offline. Every one of the 30 task statements in
the CCAR-F exam guide maps to something here.

The four exercises in [`../exercises/`](../exercises/) are the guide's own
suggested projects — broad, open-ended, no way to tell whether you got them
right. These are narrower and they grade themselves.

## Setup

```bash
pip install -r drills/requirements.txt
cd drills
pytest -q                       # everything
pytest d1_agentic_loop -q       # one drill
python3 harness/config_lint.py d3_config/workspace
```

No API key and no network. Two mock harnesses do the work:
`harness/mock_claude.py` scripts model turns so tests can assert on
`stop_reason` handling and what your loop appended to the conversation, and
`harness/mock_task.py` scripts subagents so tests can assert on orchestration
shape — which agents were spawned, in how many turns, and what was in each
prompt.

`mock_task.py` makes context isolation mechanical rather than asserted: a
subagent behaviour is a function of the prompt string and nothing else. A
coordinator that forgets to pass prior findings forward doesn't fail a style
check — the subagent genuinely cannot see them and produces the wrong answer,
exactly as in production.

Every drill starts as a file of `NotImplementedError` with the requirements in
the docstring. **All tests failing on a fresh checkout is correct** — that's the
starting line. Reference implementations are in `solutions/`, and the value of
this collapses if you read them first.

## The drills

| Drill | What you implement | Objectives |
|---|---|---|
| [`d1_agentic_loop/`](d1_agentic_loop/) | The loop: `stop_reason` branching, tool result accumulation, parallel tool calls in one turn, runaway guard | 1.1 |
| [`d1_hooks/`](d1_hooks/) | Outgoing-call interception against a refund ceiling, `PostToolUse` date normalization across three formats, structured escalation handoff | 1.5, 1.4 |
| [`d1_coordinator/`](d1_coordinator/) | Hub-and-spoke orchestration: dynamic subagent selection, scope partitioning, parallel Task spawning, explicit context passing, gap-driven refinement | 1.2, 1.3 |
| [`d2_errors/`](d2_errors/) | Four-category error contract with `isRetryable`, empty-result vs access-failure, retry decisions, partial-result subagent reports | 2.2, 5.3 |
| [`d3_config/`](d3_config/) | A real Claude Code config tree, graded by linter: hierarchy, `@import`, path-scoped rules, skill frontmatter, `.mcp.json` | 3.1, 3.2, 3.3, 2.4 |
| [`d4_extraction/`](d4_extraction/) | JSON schema with nullable fields and `other`+detail enums, `tool_choice` selection, semantic validation, retry-viability decisions | 4.3, 4.4 |
| [`d5_context/`](d5_context/) | Tool-output trimming, case-facts extraction, position-effect ordering, escalation triggers | 5.1, 5.2 |
| [`d5_state/`](d5_state/) | Scratchpad files, phase summarisation before spawning, structured state export and manifest-based crash recovery | 5.4 |
| [`d5_provenance/`](d5_provenance/) | Claim-source mappings through synthesis, conflict annotation, temporal vs contested figures, coverage reporting | 5.6 |
| [`decisions/`](decisions/) | Written judgment calls with an answer key — the objectives with no artefact to lint | 1.6, 1.7, 2.5, 3.4, 3.5, 4.5, 4.6, 5.5 |

## Objective coverage

Every task statement, and where it's practised.

| Obj | Task statement | Where |
|---|---|---|
| 1.1 | Agentic loops, `stop_reason` control flow | `d1_agentic_loop` |
| 1.2 | Coordinator–subagent orchestration | `d1_coordinator` |
| 1.3 | Subagent invocation, context passing, spawning | `d1_coordinator` |
| 1.4 | Multi-step workflows: enforcement, handoff | `d1_hooks` |
| 1.5 | Hooks: interception and normalization | `d1_hooks` |
| 1.6 | Task decomposition strategies | decisions §2 |
| 1.7 | Session state, resumption, forking | decisions §3 |
| 2.1 | Tool descriptions and boundaries | `../exercises/01` |
| 2.2 | Structured error responses | `d2_errors` |
| 2.3 | Tool distribution, `tool_choice` | `d4_extraction`, `../exercises/01` |
| 2.4 | MCP server integration and scoping | `d3_config` |
| 2.5 | Built-in tool selection | decisions §6 |
| 3.1 | CLAUDE.md hierarchy and modularity | `d3_config` |
| 3.2 | Slash commands and skills | `d3_config` |
| 3.3 | Path-specific rules | `d3_config` |
| 3.4 | Plan mode vs direct execution | decisions §1 |
| 3.5 | Iterative refinement | decisions §9 |
| 3.6 | Claude Code in CI/CD | `../exercises/02` |
| 4.1 | Explicit criteria, false positives | `../exercises/02` |
| 4.2 | Few-shot prompting | `../exercises/03` |
| 4.3 | Structured output via `tool_use` | `d4_extraction` |
| 4.4 | Validation, retry, feedback loops | `d4_extraction` |
| 4.5 | Batch processing strategy | decisions §4 |
| 4.6 | Multi-instance and multi-pass review | decisions §5 |
| 5.1 | Preserving info across long interactions | `d5_context` |
| 5.2 | Escalation and ambiguity resolution | `d5_context`, decisions §7 |
| 5.3 | Error propagation across agents | `d2_errors` |
| 5.4 | Context in large codebase exploration | `d5_state` |
| 5.5 | Human review, confidence calibration | decisions §8 |
| 5.6 | Provenance and uncertainty in synthesis | `d5_provenance` |

## Suggested order

Domain 1 is 27% of the exam and the loop is the foundation everything else sits
on, so start there.

1. `d1_agentic_loop` — the control flow
2. `d1_hooks` — enforcement on top of it
3. `d1_coordinator` — orchestration above a single agent
4. `d2_errors` — what tools hand back
5. `d3_config` — 20% of the exam, and pure recall you can't reason your way to
6. `d4_extraction` — schemas and the validation loop
7. `d5_context`, `d5_state`, `d5_provenance` — the reliability layer
8. `decisions` — after the code, while the mechanics are fresh

Then run a timed exam in the [quiz app](../docs/index.html) and let the
per-objective breakdown tell you where to go back.
