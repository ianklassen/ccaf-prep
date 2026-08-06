"""
Hook patterns for programmatic enforcement.

Exam Task 1.4/1.5: when a business rule requires deterministic compliance
(identity verification before financial operations, refund thresholds),
enforce it in code. Prompt instructions alone have a non-zero failure rate --
that's the distinction being tested. These hooks intercept tool calls/results
*outside* the model's control.
"""

from tools import REFUND_THRESHOLD


class SessionState:
    """Tracks what prerequisites have been satisfied this session."""

    def __init__(self):
        self.verified_customer_id: str | None = None


def pre_tool_call_hook(tool_name: str, tool_input: dict, session: SessionState) -> dict | None:
    """
    Intercepts an outgoing tool call before it executes.

    Return None to allow the call through unmodified.
    Return a dict to short-circuit the call and return this result instead
    (e.g. blocking process_refund and redirecting to escalation).
    """

    # TODO (README step 4): block lookup_order / process_refund until
    # session.verified_customer_id is set. Return a structured "blocked"
    # result explaining what's missing, so the agent knows to call
    # get_customer first -- don't just silently drop the call.
    if tool_name in ("lookup_order", "process_refund") and session.verified_customer_id is None:
        return {
            "isError": True,
            "errorCategory": "TODO",
            "isRetryable": True,
            "message": "TODO: explain that get_customer must run first",
        }

    # TODO: block process_refund above REFUND_THRESHOLD and redirect to
    # escalate_to_human instead. This is the "blocking refunds above $500"
    # example from Task 1.5 -- the hook decides, not the prompt.
    if tool_name == "process_refund" and tool_input.get("amount", 0) > REFUND_THRESHOLD:
        return {
            "isError": True,
            "errorCategory": "business",
            "isRetryable": False,
            "message": "TODO: explain this needs escalate_to_human instead",
        }

    return None


def post_tool_result_hook(tool_name: str, result: dict, session: SessionState) -> dict:
    """
    Intercepts a tool result before the model sees it.

    Use this to (a) update session state -- e.g. record the verified
    customer_id once get_customer succeeds -- and (b) normalize heterogeneous
    data formats from different tools before they hit the model's context
    (Task 1.5's Unix-timestamp / ISO-8601 / numeric-status-code example).
    """

    if tool_name == "get_customer" and not result.get("isError"):
        # TODO: set session.verified_customer_id here
        pass

    # TODO: add any format normalization you want to practice -- e.g. if
    # lookup_order returned a Unix timestamp in one field and an ISO 8601
    # string in another, normalize both to one format here before the model
    # reasons over them.

    return result
