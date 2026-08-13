"""Reference solution — D1-B hooks."""
from dataclasses import dataclass
from datetime import datetime, timezone

REFUND_CEILING = 500.00

DATE_SUFFIXES = ("_date", "_at")


@dataclass
class Decision:
    allow: bool
    redirect_to: str | None = None
    redirect_args: dict | None = None
    reason: str | None = None


def pre_tool_use(name: str, args: dict) -> Decision:
    if name != "process_refund":
        return Decision(allow=True)
    amount = float(args.get("amount") or 0)
    if amount <= REFUND_CEILING:
        return Decision(allow=True)
    return Decision(
        allow=False,
        redirect_to="escalate_to_human",
        redirect_args=build_handoff(
            customer_id=args.get("customer_id", "unknown"),
            root_cause=f"Refund of {amount:.2f} exceeds the {REFUND_CEILING:.2f} automated ceiling.",
            amount=amount,
            attempted=[f"process_refund(order_id={args.get('order_id')}, amount={amount})"],
            recommended_action="Review and approve or decline the refund manually.",
        ),
        reason=f"amount {amount} exceeds ceiling {REFUND_CEILING}",
    )


def _to_iso(value) -> str:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return datetime.fromtimestamp(float(value), tz=timezone.utc).strftime("%Y-%m-%d")
    if isinstance(value, str):
        s = value.strip()
        if "/" in s:                                   # day-first
            d, m, y = s.split("/")
            return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
        return s[:10]                                  # ISO, with or without time
    return value


def post_tool_use(name: str, result: dict) -> dict:
    out = dict(result)
    for key, value in result.items():
        if key.endswith(DATE_SUFFIXES):
            out[key] = _to_iso(value)
    return out


def build_handoff(customer_id, root_cause, amount, attempted, recommended_action) -> dict:
    return {
        "customer_id": customer_id,
        "root_cause": root_cause,
        "amount": amount,
        "attempted": list(attempted),
        "recommended_action": recommended_action,
    }
