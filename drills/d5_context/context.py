"""DRILL D5 — Context preservation and escalation.

Objectives: 5.1 (case facts, trimming verbose tool output, position
            effects), 5.2 (escalation triggers)

Run:  pytest d5_context -q
"""

RETURN_RELEVANT = ("order_id", "purchase_date", "status", "total", "items")


def trim_order(order: dict) -> dict:
    """Keep only the fields return handling needs.

    A single lookup_order returns 40+ fields; five matter. Trimming
    before the result enters the conversation is cheaper than
    summarizing it lossily afterwards. Keep exactly RETURN_RELEVANT
    (those that are present) and drop everything else.
    """
    # TODO
    raise NotImplementedError


def case_facts(turns: list[dict]) -> dict:
    """Extract the facts that must survive summarization.

    Each turn may carry any of: order_id, amount, promised_date,
    status, commitment. Later turns override earlier ones for the same
    key. Return a flat dict of only the keys that appeared.

    This block is injected into every prompt OUTSIDE the summarized
    history, which is what stops "$47.50" degrading into "a partial
    refund" over a long session.
    """
    # TODO
    raise NotImplementedError


def order_for_position_effects(summary: str, sections: list[tuple[str, str]]) -> str:
    """Assemble a long aggregated input that resists lost-in-the-middle.

    Put the key-findings summary FIRST, then each (heading, body) under
    an explicit, visible section header. Return the assembled string.
    """
    # TODO
    raise NotImplementedError


def should_escalate(message: str, *, policy_covers_request: bool,
                    progress_possible: bool) -> tuple[bool, str]:
    """Return (escalate, reason).

    Escalate when ANY of these hold, checked in this priority order:
      1. the customer explicitly asks for a human   -> "customer_request"
      2. policy does not cover the request          -> "policy_gap"
      3. no meaningful progress is possible         -> "no_progress"
    Otherwise (False, "resolve").

    Do NOT escalate on frustration alone. Sentiment is not complexity.
    Treat any of these as an explicit request: "speak to a human",
    "talk to a person", "real person", "human agent", "speak to someone",
    "transfer me", "put me through", "manager".
    """
    # TODO
    raise NotImplementedError
