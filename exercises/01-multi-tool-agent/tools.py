"""
Tool definitions for the multi-tool support agent.

Two of these tools (get_customer, lookup_order) are deliberately given weak,
overlapping descriptions below. Your first task is to rewrite the descriptions
so tool selection is reliable -- see README.md step 1 and exam Task 2.1.

Each mock backend function returns a structured result. On failure, return a
dict with isError=True and structured metadata rather than a bare string --
see README.md step 3 and exam Task 2.2.
"""

from typing import Optional

# ---------------------------------------------------------------------------
# TODO (step 1): rewrite these descriptions.
#
# Weak version, on purpose -- both sound like "get info about a thing":
#   get_customer:  "Retrieves customer information"
#   lookup_order:  "Retrieves order details"
#
# Your version should specify: input formats accepted, 2-3 example queries
# that should route here, and an explicit boundary ("use this when X, not
# when Y") that distinguishes it from the other similar tool.
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "get_customer",
        "description": "TODO: rewrite -- see module docstring",
        "input_schema": {
            "type": "object",
            "properties": {
                "identifier": {
                    "type": "string",
                    "description": "Customer email, phone, or account ID",
                }
            },
            "required": ["identifier"],
        },
    },
    {
        "name": "lookup_order",
        "description": "TODO: rewrite -- see module docstring",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order number, e.g. ORD-12345"},
                "customer_id": {
                    "type": "string",
                    "description": "Verified customer ID from get_customer (required before lookup)",
                },
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "process_refund",
        "description": (
            "Processes a refund for a verified order. Requires a verified customer_id "
            "(obtained via get_customer) and an order_id with a confirmed issue. "
            "Refunds above the policy threshold will be blocked by hook enforcement "
            "and redirected to escalate_to_human -- do not attempt to bypass this."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "string"},
                "order_id": {"type": "string"},
                "amount": {"type": "number"},
                "reason": {"type": "string"},
            },
            "required": ["customer_id", "order_id", "amount", "reason"],
        },
    },
    {
        "name": "escalate_to_human",
        "description": (
            "Hands off the conversation to a human agent. Use when: the customer "
            "explicitly requests a human, the request falls outside policy (a gap, "
            "not just a hard case), or a refund exceeds the automatic threshold. "
            "Requires a structured handoff summary -- see hooks.py."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "string"},
                "root_cause": {"type": "string"},
                "recommended_action": {"type": "string"},
                "amount": {"type": "number"},
            },
            "required": ["customer_id", "root_cause", "recommended_action"],
        },
    },
]

REFUND_THRESHOLD = 500.00

# Fake in-memory "backend" for the exercise
_CUSTOMERS = {
    "alice@example.com": {"customer_id": "CUST-001", "name": "Alice Nguyen"},
}
_ORDERS = {
    "ORD-12345": {"customer_id": "CUST-001", "status": "delivered", "total": 89.99},
}


def get_customer(identifier: str) -> dict:
    record = _CUSTOMERS.get(identifier)
    if not record:
        # TODO (step 3): is this a validation error, or a valid empty result?
        # It's neither "the system failed" nor "here's your data" -- decide
        # how to represent "no match found" so the agent can ask for another
        # identifier rather than guessing (Task 5.2).
        return {
            "isError": True,
            "errorCategory": "TODO",
            "isRetryable": False,
            "message": "TODO: human-readable explanation",
        }
    return {"isError": False, **record}


def lookup_order(order_id: str, customer_id: Optional[str] = None) -> dict:
    order = _ORDERS.get(order_id)
    if not order:
        return {
            "isError": True,
            "errorCategory": "validation",
            "isRetryable": False,
            "message": f"No order found for {order_id}.",
        }
    if customer_id and order["customer_id"] != customer_id:
        return {
            "isError": True,
            "errorCategory": "permission",
            "isRetryable": False,
            "message": "Order does not belong to the verified customer.",
        }
    return {"isError": False, **order}


def process_refund(customer_id: str, order_id: str, amount: float, reason: str) -> dict:
    # NOTE: threshold enforcement belongs in hooks.py, not here -- this function
    # assumes it was already cleared. See README step 4 / Task 1.5 on why
    # enforcement must be programmatic, not left to this function trusting its caller.
    order = _ORDERS.get(order_id)
    if not order or order["customer_id"] != customer_id:
        return {
            "isError": True,
            "errorCategory": "validation",
            "isRetryable": False,
            "message": "Cannot refund: order/customer mismatch.",
        }
    return {"isError": False, "refunded": amount, "order_id": order_id, "reason": reason}


def escalate_to_human(customer_id: str, root_cause: str, recommended_action: str, amount: float = 0) -> dict:
    # TODO (README step 4/5): this is where a structured handoff summary should
    # be compiled -- customer ID, root cause, dollar amount, recommended action --
    # since the human agent has no access to the conversation transcript (Task 1.4).
    return {
        "isError": False,
        "handoff": {
            "customer_id": customer_id,
            "root_cause": root_cause,
            "recommended_action": recommended_action,
            "amount": amount,
        },
    }
