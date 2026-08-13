"""Reference solution — D5 context and escalation."""
RETURN_RELEVANT = ("order_id", "purchase_date", "status", "total", "items")

FACT_KEYS = ("order_id", "amount", "promised_date", "status", "commitment")

HUMAN_REQUEST = (
    "speak to a human", "talk to a human", "speak with a human", "human agent",
    "talk to a person", "speak to a person", "real person", "speak to someone",
    "talk to someone", "transfer me", "put me through", "manager",
)


def trim_order(order):
    return {k: order[k] for k in RETURN_RELEVANT if k in order}


def case_facts(turns):
    facts = {}
    for turn in turns:
        for k in FACT_KEYS:
            if k in turn:
                facts[k] = turn[k]
    return facts


def order_for_position_effects(summary, sections):
    parts = ["=== KEY FINDINGS ===", summary, ""]
    for heading, body in sections:
        parts += [f"=== {heading} ===", body, ""]
    return "\n".join(parts)


def should_escalate(message, *, policy_covers_request, progress_possible):
    low = message.lower()
    if any(p in low for p in HUMAN_REQUEST):
        return True, "customer_request"
    if not policy_covers_request:
        return True, "policy_gap"
    if not progress_possible:
        return True, "no_progress"
    return False, "resolve"
