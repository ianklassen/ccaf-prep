"""
Semantic validation. Schema syntax errors are already eliminated by tool_use
(Task 4.3) -- this catches the errors that survive a syntactically valid
extraction: values that don't sum, fields in the wrong place, internal
contradictions.
"""


def semantic_validate(extraction: dict) -> list[str]:
    """Returns a list of human-readable validation errors, empty if valid."""
    errors = []

    # TODO: check calculated_total actually equals the sum of line_items.
    line_items = extraction.get("line_items", [])
    calculated = extraction.get("calculated_total")
    actual_sum = sum(item.get("amount", 0) for item in line_items)
    if calculated is not None and abs(actual_sum - calculated) > 0.01:
        errors.append(
            f"calculated_total ({calculated}) does not match sum of line_items ({actual_sum})"
        )

    # TODO: if stated_total is present and disagrees with calculated_total,
    # is that a validation error, or is it exactly what conflict_detected
    # exists to capture? (Hint: per Task 4.4, annotate the conflict rather
    # than treating disagreement between two credible-but-different values
    # as something to force into agreement.)
    stated = extraction.get("stated_total")
    if stated is not None and calculated is not None and abs(stated - calculated) > 0.01:
        if not extraction.get("conflict_detected"):
            errors.append(
                "stated_total and calculated_total disagree but conflict_detected is False"
            )

    # TODO: if document_type == "other", document_type_detail should not be null.
    if extraction.get("document_type") == "other" and not extraction.get("document_type_detail"):
        errors.append("document_type is 'other' but document_type_detail is missing")

    return errors
