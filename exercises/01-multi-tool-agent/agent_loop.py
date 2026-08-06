"""
Agentic loop skeleton.

Exam Task 1.1: the loop lifecycle is send -> inspect stop_reason -> execute
tool(s) -> append results -> repeat, terminating on "end_turn". The exam
explicitly calls out three anti-patterns to avoid -- they're marked below.

Requires: pip install anthropic
Set ANTHROPIC_API_KEY in your environment to actually run this.
"""

import json
import os

import anthropic

from tools import TOOLS, get_customer, lookup_order, process_refund, escalate_to_human
from hooks import SessionState, pre_tool_call_hook, post_tool_result_hook

TOOL_FUNCS = {
    "get_customer": get_customer,
    "lookup_order": lookup_order,
    "process_refund": process_refund,
    "escalate_to_human": escalate_to_human,
}

SYSTEM_PROMPT = """You are a customer support resolution agent. Handle returns,
billing disputes, and account issues. Verify customer identity via get_customer
before any order-related operation. Escalate to a human when the customer
explicitly asks, when policy doesn't cover the situation, or when you can't
make progress -- not based on how you feel about your own confidence."""


def run_agent(user_message: str, max_iterations: int = 15) -> str:
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))
    session = SessionState()
    messages = [{"role": "user", "content": user_message}]

    # TODO (README step 2 / anti-pattern #1): do NOT use max_iterations as your
    # *primary* stop condition. It's a safety backstop only. The real stop
    # condition is response.stop_reason == "end_turn". If you find yourself
    # relying on this counter to end the loop in normal operation, something
    # upstream is wrong.
    for _ in range(max_iterations):
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # TODO (anti-pattern #2): do not terminate the loop by checking for the
        # presence of assistant text content. A model can emit reasoning text
        # *and* still request a tool call in the same turn -- stop_reason is
        # the only reliable signal.
        # TODO (anti-pattern #3): do not parse natural-language phrases like
        # "I'm done" or "here's my final answer" out of the assistant's text
        # to decide whether to stop.

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            # TODO: extract and return the final text content
            return "TODO: extract final text from response.content"

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue

                # TODO (README step 4): run pre_tool_call_hook here. If it
                # returns a non-None result, use that instead of calling the
                # real tool function -- this is the enforcement point.
                blocked = pre_tool_call_hook(block.name, block.input, session)

                if blocked is not None:
                    result = blocked
                else:
                    result = TOOL_FUNCS[block.name](**block.input)

                # TODO: run post_tool_result_hook here to update session state
                # and normalize the result before it goes back to the model.
                result = post_tool_result_hook(block.name, result, session)

                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(result),
                        "is_error": bool(result.get("isError")),
                    }
                )

            # TODO: append tool_results as a user message so the model can
            # reason over them on the next iteration.
            messages.append({"role": "user", "content": tool_results})
            continue

        # Any other stop_reason (max_tokens, etc.) -- decide how to handle.
        break

    return "TODO: handle loop exit without end_turn (hit max_iterations)"


if __name__ == "__main__":
    print(run_agent("I want to return order ORD-12345, it arrived damaged."))
