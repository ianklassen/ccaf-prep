"""Reference solution — D4 extraction."""
import json

DOC_TYPES = ["invoice", "purchase_order", "credit_memo", "receipt", "statement"]


def invoice_schema():
    return {
        "type": "object",
        "properties": {
            "invoice_number": {"type": "string"},
            "purchase_order_number": {"type": ["string", "null"],
                                      "description": "null when the invoice carries no PO reference"},
            "document_type": {"type": "string", "enum": DOC_TYPES + ["other", "unclear"]},
            "document_type_detail": {"type": ["string", "null"],
                                     "description": "free text when document_type is 'other'"},
            "line_items": {"type": "array", "items": {"type": "object", "properties": {
                "description": {"type": ["string", "null"]}, "amount": {"type": "number"}}}},
            "stated_total": {"type": ["number", "null"], "description": "as printed on the document"},
            "calculated_total": {"type": ["number", "null"], "description": "sum of line items"},
            "conflict_detected": {"type": "boolean"},
            "currency": {"type": ["string", "null"]},
        },
        "required": ["invoice_number", "line_items", "document_type", "conflict_detected"],
    }


def tool_choice_for(known_document_type):
    if known_document_type:
        return {"type": "tool", "name": "extract_metadata"}
    return "any"


def semantic_validate(extraction):
    errors = []
    items = extraction.get("line_items") or []
    stated = extraction.get("stated_total")
    if stated is not None and items:
        total = sum(float(i.get("amount") or 0) for i in items)
        if abs(total - float(stated)) > 0.01:
            errors.append(f"line items sum to {total:.2f} but stated_total is {stated}")
    if extraction.get("conflict_detected"):
        errors.append("conflict_detected is true: the source contains inconsistent values")
    cur = extraction.get("currency")
    if cur is not None and not (isinstance(cur, str) and len(cur) == 3 and cur.isupper()):
        errors.append(f"currency {cur!r} is not a 3-letter uppercase ISO code")
    return errors


def should_retry_extraction(errors, source_text, attempts, max_attempts=2):
    if not errors or attempts >= max_attempts:
        return False
    return not all("not present in source" in e for e in errors)


def build_retry_prompt(source_text, failed, errors):
    return (
        "The previous extraction failed validation. Correct it against the source document.\n\n"
        f"--- SOURCE DOCUMENT ---\n{source_text}\n\n"
        f"--- FAILED EXTRACTION ---\n{json.dumps(failed, indent=2)}\n\n"
        f"--- VALIDATION ERRORS ---\n" + "\n".join(f"- {e}" for e in errors)
    )
