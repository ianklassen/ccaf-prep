"""DRILL D1-A — Agentic loop control flow.

Objectives: 1.1 (stop_reason control flow, tool result accumulation)

Implement run_agent() so that it:

  1. Sends the conversation to the model.
  2. If stop_reason is "tool_use", executes every tool_use block in the
     response, appends BOTH the assistant turn and a user turn carrying the
     tool_result blocks, and iterates.
  3. If stop_reason is "end_turn", stops and returns the final text.

Anti-patterns the tests will catch:
  - terminating because the response contained a text block
  - terminating on a phrase in the model's prose
  - using max_turns as the primary stopping mechanism
  - failing to append tool results, so the model re-issues the same call

max_turns exists as a runaway guard only. If you hit it, that is a bug
worth surfacing, not a normal exit.

Run:  pytest d1_agentic_loop -q
"""
from typing import Callable

MODEL = "claude-sonnet-4-6"


def run_agent(client, messages, tools, execute_tool, max_turns=12):
    for _ in range(max_turns):
        resp = client.messages.create(model=MODEL, max_tokens=1024, messages=messages, tools=tools)
        messages.append({"role": "assistant", "content": content_to_api(resp.content)})
        if resp.stop_reason != "tool_use":
            return "".join(b.text for b in resp.content if b.type == "text")
        results = []
        for b in resp.content:
            if b.type == "tool_use":
                results.append({"type": "tool_result", "tool_use_id": b.id,
                                "content": execute_tool(b.name, b.input)})
        messages.append({"role": "user", "content": results})
    raise RuntimeError("max_turns exceeded — loop did not reach end_turn")


def content_to_api(blocks) -> list[dict]:
    """Helper: convert mock content blocks into API-shaped dicts.

    You may use this when appending the assistant turn to messages.
    """
    out = []
    for b in blocks:
        if b.type == "text":
            out.append({"type": "text", "text": b.text})
        elif b.type == "tool_use":
            out.append({"type": "tool_use", "id": b.id, "name": b.name, "input": b.input})
    return out
