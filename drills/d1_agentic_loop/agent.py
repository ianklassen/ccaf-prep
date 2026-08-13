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


def run_agent(
    client,
    messages: list[dict],
    tools: list[dict],
    execute_tool: Callable[[str, dict], str],
    max_turns: int = 12,
) -> str:
    """Drive the agentic loop to completion and return the final text.

    Args:
        client: object with .messages.create(**kwargs) -> response
        messages: conversation so far (mutated in place is fine)
        tools: tool definitions passed to the API
        execute_tool: callable (name, input) -> result string
        max_turns: runaway guard, not a termination condition

    Returns:
        The concatenated text of the final assistant turn.
    """
    # TODO: implement the loop.
    raise NotImplementedError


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
