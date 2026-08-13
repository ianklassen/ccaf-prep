import pytest

from d4_extraction.extraction import (
    DOC_TYPES, build_retry_prompt, invoice_schema, semantic_validate,
    should_retry_extraction, tool_choice_for,
)


def props():
    return invoice_schema()["properties"]


def test_required_fields():
    s = invoice_schema()
    assert "invoice_number" in s["required"]
    assert "line_items" in s["required"]


def test_po_number_is_nullable_and_optional():
    s = invoice_schema()
    assert "purchase_order_number" not in s.get("required", []), \
        "a required PO number pressures the model into fabricating one"
    t = props()["purchase_order_number"]["type"]
    assert "null" in (t if isinstance(t, list) else [t])


def test_enum_has_escape_hatches():
    enum = props()["document_type"]["enum"]
    for d in DOC_TYPES:
        assert d in enum
    assert "other" in enum, "unanticipated types need somewhere to go"
    assert "unclear" in enum, "genuinely ambiguous documents need a value too"
    assert "document_type_detail" in props()


def test_both_totals_and_conflict_flag_present():
    p = props()
    assert "stated_total" in p and "calculated_total" in p
    assert p["conflict_detected"]["type"] == "boolean"


def test_tool_choice_mixed_stream_is_any():
    assert tool_choice_for(False) == "any"


def test_tool_choice_forced_when_metadata_must_run_first():
    tc = tool_choice_for(True)
    assert isinstance(tc, dict) and tc.get("type") == "tool" and "name" in tc


CLEAN = {
    "invoice_number": "INV-1",
    "line_items": [{"amount": 100.00}, {"amount": 20.50}],
    "stated_total": 120.50,
    "calculated_total": 120.50,
    "conflict_detected": False,
    "currency": "USD",
}


def test_clean_extraction_has_no_semantic_errors():
    assert semantic_validate(dict(CLEAN)) == []


def test_totals_mismatch_is_caught():
    bad = dict(CLEAN, stated_total=4810.00, calculated_total=4180.00,
               line_items=[{"amount": 4180.00}])
    errs = semantic_validate(bad)
    assert errs, "a strict schema accepts this; semantic validation must not"
    assert any("4810" in e or "4810.0" in e for e in errs)


def test_rounding_tolerance():
    ok = dict(CLEAN, line_items=[{"amount": 40.17}, {"amount": 80.33}], stated_total=120.50)
    assert semantic_validate(ok) == []


def test_conflict_flag_is_reported():
    assert semantic_validate(dict(CLEAN, conflict_detected=True))


def test_bad_currency_code():
    assert semantic_validate(dict(CLEAN, currency="dollars"))


def test_no_retry_when_clean():
    assert should_retry_extraction([], "doc", attempts=0) is False


def test_retry_on_format_error():
    assert should_retry_extraction(["date is not ISO 8601"], "doc", attempts=0) is True


def test_no_retry_when_information_is_absent():
    errs = ["contract_end_date is not present in source"]
    assert should_retry_extraction(errs, "doc", attempts=0) is False, \
        "retries cannot conjure information the document does not contain"


def test_no_retry_past_budget():
    assert should_retry_extraction(["date is not ISO 8601"], "doc", attempts=2, max_attempts=2) is False


def test_retry_prompt_carries_document_extraction_and_errors():
    p = build_retry_prompt("ACME INVOICE 4810 total", {"stated_total": 4810.0}, ["totals do not match"])
    assert "ACME INVOICE" in p, "the source document must be included"
    assert "4810" in p, "the failed extraction must be included"
    assert "totals do not match" in p, "the specific validation error must be included"
