import pytest

from d2_errors.errors import (
    BUSINESS, PERMISSION, TRANSIENT, VALIDATION,
    empty_result, should_retry, subagent_report, tool_error,
)


def test_transient_is_retryable():
    e = tool_error(TRANSIENT, "Payments gateway timed out after 30s")
    assert e["isError"] is True
    assert e["errorCategory"] == TRANSIENT
    assert e["isRetryable"] is True


@pytest.mark.parametrize("cat", [VALIDATION, BUSINESS, PERMISSION])
def test_non_transient_is_not_retryable(cat):
    e = tool_error(cat, "nope")
    assert e["isRetryable"] is False, f"{cat} must not be marked retryable"


def test_message_is_preserved():
    e = tool_error(VALIDATION, "order_id must match ORD-[0-9]{6}")
    assert "ORD-" in e["message"]


def test_business_error_carries_customer_safe_wording():
    e = tool_error(BUSINESS, "Refund window closed 12 days ago",
                   customer_message="This order is past our 30-day refund window.")
    assert e["customerMessage"] == "This order is past our 30-day refund window."


def test_unknown_category_raises():
    with pytest.raises(ValueError):
        tool_error("temporary", "typo'd category")


def test_empty_result_is_not_an_error():
    r = empty_result({"customer_id": "C-1"})
    assert r["isError"] is False
    assert r.get("isRetryable") is not True


def test_empty_result_is_distinguishable_from_a_failure():
    empty = empty_result({"customer_id": "C-1"})
    failure = tool_error(TRANSIENT, "order index unreachable")
    assert empty["isError"] != failure["isError"]
    assert "C-1" in str(empty), "echo the query so the agent knows what returned nothing"


def test_retry_only_on_transient_within_budget():
    t = tool_error(TRANSIENT, "503")
    assert should_retry(t, attempts_so_far=1, max_attempts=3) is True
    assert should_retry(t, attempts_so_far=3, max_attempts=3) is False


def test_no_retry_on_business_rule():
    b = tool_error(BUSINESS, "outside refund window")
    assert should_retry(b, attempts_so_far=1, max_attempts=3) is False


def test_no_retry_on_empty_result():
    assert should_retry(empty_result({"q": 1}), attempts_so_far=1) is False


def test_report_ok():
    r = subagent_report(successes=[{"doc": 1}, {"doc": 2}], failures=[], attempted="analyze 2 docs")
    assert r["status"] == "ok"
    assert len(r["results"]) == 2


def test_report_partial_keeps_both_sides():
    r = subagent_report(
        successes=[{"doc": i} for i in range(7)],
        failures=[tool_error(TRANSIENT, "502 on doc 8")],
        attempted="analyze 8 docs",
    )
    assert r["status"] == "partial"
    assert len(r["results"]) == 7, "successes must survive a sibling failure"
    assert len(r["errors"]) == 1, "failures must not be swallowed"
    assert "8 docs" in r["attempted"]


def test_report_failed():
    r = subagent_report(successes=[], failures=[tool_error(TRANSIENT, "all down")], attempted="analyze 8 docs")
    assert r["status"] == "failed"
