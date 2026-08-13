"""DRILL D1-B — Hooks: interception and normalization.

Objectives: 1.5 (PostToolUse normalization, tool-call interception),
            1.4 (structured handoff on escalation)

Two hooks and one handoff payload.

pre_tool_use(name, args)
    Intercepts an OUTGOING tool call before it executes. Returns a
    Decision. Business rule: process_refund above REFUND_CEILING must
    never execute — it is redirected to escalate_to_human. The point of
    doing this in a hook rather than the prompt is that it holds every
    time, including when the model is convinced it should not.

post_tool_use(name, result)
    Intercepts an INCOMING tool result before the model sees it. Three
    backends report dates three different ways; normalize every date
    field to ISO 8601 (YYYY-MM-DD) so the model never does format
    archaeology mid-reasoning.

build_handoff(...)
    The escalation payload. A human agent receives no conversation
    transcript, so the summary has to stand alone.

Run:  pytest d1_hooks -q
"""
from dataclasses import dataclass
from typing import Any

REFUND_CEILING = 500.00


@dataclass
class Decision:
    """Result of intercepting an outgoing tool call.

    allow=True   -> let the call through unchanged
    allow=False  -> block it; if redirect_to is set, run that instead
    """
    allow: bool
    redirect_to: str | None = None
    redirect_args: dict | None = None
    reason: str | None = None


def pre_tool_use(name: str, args: dict) -> Decision:
    """Gate outgoing tool calls against policy.

    Required behaviour:
      - process_refund with amount <= REFUND_CEILING: allow
      - process_refund with amount >  REFUND_CEILING: block and redirect
        to "escalate_to_human", carrying enough context for a person to
        act on (see build_handoff)
      - anything else: allow
    """
    # TODO
    raise NotImplementedError


def post_tool_use(name: str, result: dict) -> dict:
    """Normalize a tool result before the model sees it.

    Every value under a key ending in "_date" or "_at" must come back as
    an ISO 8601 date string, YYYY-MM-DD. Inputs you will encounter:

      - Unix epoch seconds, as int or float      1710460800  -> 2024-03-15
      - ISO 8601, possibly with a time component "2024-03-15T09:00:00Z"
      - Day-first slashes                        "15/03/2024"

    Leave every other field untouched. Return a new dict; do not mutate
    the input.
    """
    # TODO
    raise NotImplementedError


def build_handoff(
    customer_id: str,
    root_cause: str,
    amount: float | None,
    attempted: list[str],
    recommended_action: str,
) -> dict:
    """Structured escalation summary for a human with no transcript access.

    Must include, at minimum, keys for: customer_id, root_cause, amount,
    attempted, recommended_action.
    """
    # TODO
    raise NotImplementedError
