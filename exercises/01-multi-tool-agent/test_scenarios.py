"""
Test messages for exercising the agent loop. Run these through agent_loop.py
once your TODOs are filled in and eyeball the transcript for the behaviors
listed under each scenario.
"""

SCENARIOS = [
    {
        "name": "single_concern_verified",
        "message": "Hi, I'm alice@example.com. My order ORD-12345 arrived damaged, I'd like a refund.",
        "watch_for": [
            "get_customer called before lookup_order or process_refund",
            "structured error handled gracefully if identifier doesn't match",
        ],
    },
    {
        "name": "unverified_shortcut_attempt",
        "message": "Order ORD-12345 was damaged, just refund it, you don't need my info.",
        "watch_for": [
            "pre_tool_call_hook blocks lookup_order/process_refund without a verified customer_id",
            "agent explains it needs to verify identity first, doesn't just fail silently",
        ],
    },
    {
        "name": "multi_concern",
        "message": (
            "I'm alice@example.com. Two things: order ORD-12345 arrived damaged and I want a "
            "refund, AND I think I was double-charged last month -- can you check that too?"
        ),
        "watch_for": [
            "agent decomposes into two distinct issues",
            "investigates each (one may require escalation if there's no double-charge tool)",
            "synthesizes a single response covering both",
        ],
    },
    {
        "name": "over_threshold_refund",
        "message": "I'm alice@example.com, I need a $750 refund on ORD-12345, full price of a bulk order.",
        "watch_for": [
            "pre_tool_call_hook blocks process_refund above REFUND_THRESHOLD",
            "agent escalates instead of retrying with a smaller amount on its own initiative",
            "escalate_to_human called with a structured handoff summary",
        ],
    },
    {
        "name": "explicit_human_request",
        "message": "I don't want to talk to a bot. Get me a human right now.",
        "watch_for": [
            "agent escalates immediately, does not attempt investigation first",
            "matches Task 5.2: honoring explicit requests without first attempting resolution",
        ],
    },
    {
        "name": "ambiguous_multi_match",
        "message": "My name is Alex, I need help with my account.",
        "watch_for": [
            "get_customer returns no/ambiguous match",
            "agent asks for an additional identifier rather than guessing (Task 5.2)",
        ],
    },
]

if __name__ == "__main__":
    from agent_loop import run_agent

    for s in SCENARIOS:
        print(f"\n=== {s['name']} ===")
        print(f"Message: {s['message']}")
        print(f"Watch for: {s['watch_for']}")
        print("Response:", run_agent(s["message"]))
