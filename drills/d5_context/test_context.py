from d5_context.context import (
    RETURN_RELEVANT, case_facts, order_for_position_effects, should_escalate, trim_order,
)

FAT = {
    "order_id": "A-1", "purchase_date": "2024-03-15", "status": "delivered",
    "total": 41.99, "items": [{"sku": "X"}],
    "warehouse_code": "WH-04", "carrier_scan_events": [1, 2, 3] * 12,
    "fulfillment_flags": {"a": 1}, "picker_id": "P-9", "route_hash": "abc123",
    "internal_notes": "n/a", "billing_system_ref": "B-1",
}


def test_trim_keeps_only_relevant_fields():
    out = trim_order(dict(FAT))
    assert set(out) == set(RETURN_RELEVANT)


def test_trim_preserves_values():
    out = trim_order(dict(FAT))
    assert out["total"] == 41.99 and out["order_id"] == "A-1"


def test_trim_is_substantially_smaller():
    assert len(str(trim_order(dict(FAT)))) < len(str(FAT)) / 2


def test_trim_tolerates_missing_fields():
    out = trim_order({"order_id": "A-2", "warehouse_code": "WH-1"})
    assert out == {"order_id": "A-2"}


def test_case_facts_collects_across_turns():
    f = case_facts([
        {"order_id": "A-1"},
        {"amount": 47.50},
        {"promised_date": "2024-03-14", "commitment": "expedited replacement"},
    ])
    assert f["order_id"] == "A-1"
    assert f["amount"] == 47.50
    assert f["promised_date"] == "2024-03-14"
    assert f["commitment"] == "expedited replacement"


def test_later_turns_override():
    f = case_facts([{"amount": 20.00}, {"amount": 47.50}])
    assert f["amount"] == 47.50


def test_case_facts_omits_absent_keys():
    assert "promised_date" not in case_facts([{"order_id": "A-1"}])


def test_case_facts_keeps_precision():
    f = case_facts([{"amount": 47.50, "promised_date": "2024-03-14"}])
    assert f["amount"] == 47.50, "the exact figure must survive, not 'a partial refund'"


def test_summary_comes_first():
    out = order_for_position_effects("KEY: three findings", [("Alpha", "a"), ("Beta", "b")])
    assert out.index("KEY: three findings") < out.index("Alpha")


def test_sections_have_visible_headers():
    out = order_for_position_effects("KEY", [("Alpha", "body a"), ("Beta", "body b")])
    for h in ("Alpha", "Beta"):
        assert h in out
    assert out.index("Alpha") < out.index("Beta")


def test_explicit_human_request_escalates():
    for msg in ["Put me through to a person.", "I want to talk to a human agent",
                "transfer me", "Can I speak to someone please", "get me a manager"]:
        esc, reason = should_escalate(msg, policy_covers_request=True, progress_possible=True)
        assert esc is True, f"failed to escalate: {msg}"
        assert reason == "customer_request"


def test_frustration_alone_does_not_escalate():
    esc, reason = should_escalate(
        "This is the third time and I am furious about it.",
        policy_covers_request=True, progress_possible=True)
    assert esc is False, "sentiment is not a reliable proxy for complexity"
    assert reason == "resolve"


def test_policy_gap_escalates():
    esc, reason = should_escalate("Will you match a competitor's price?",
                                  policy_covers_request=False, progress_possible=True)
    assert esc is True and reason == "policy_gap"


def test_no_progress_escalates():
    esc, reason = should_escalate("Still not working.",
                                  policy_covers_request=True, progress_possible=False)
    assert esc is True and reason == "no_progress"


def test_explicit_request_outranks_other_triggers():
    esc, reason = should_escalate("Just put me through to a person.",
                                  policy_covers_request=False, progress_possible=False)
    assert reason == "customer_request", "an explicit request is honoured immediately"


def test_straightforward_case_resolves():
    esc, reason = should_escalate("My screen arrived cracked, here is a photo.",
                                  policy_covers_request=True, progress_possible=True)
    assert esc is False and reason == "resolve"
