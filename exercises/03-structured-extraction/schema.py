"""
Extraction tool schema. Fill in the TODOs per README step 1.

Design considerations the exam tests directly (Task 4.3):
- required vs. optional fields
- nullable fields to prevent the model fabricating values when info is absent
- enum fields with an "other" + detail string pattern for extensible categories
"""

EXTRACT_INVOICE_TOOL = {
    "name": "extract_invoice_data",
    "description": (
        "Extracts structured data from an invoice or receipt document. "
        "Use null for any field not present in the source -- never fabricate a value."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "vendor_name": {
                "type": "string",
                "description": "TODO: is this genuinely always present? If so, required.",
            },
            "invoice_date": {
                "type": ["string", "null"],
                "description": "ISO 8601 date, or null if not stated in the document.",
            },
            "line_items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "description": {"type": "string"},
                        "amount": {"type": "number"},
                    },
                    "required": ["description", "amount"],
                },
            },
            "stated_total": {
                "type": ["number", "null"],
                "description": "The total as printed on the document, or null if absent.",
            },
            "calculated_total": {
                "type": "number",
                "description": (
                    "Sum of line_items amounts, calculated by you. Used downstream to "
                    "flag discrepancies against stated_total -- see Task 4.4."
                ),
            },
            "document_type": {
                "type": "string",
                "enum": ["invoice", "receipt", "credit_note", "other"],
                "description": "TODO: if 'other', where does the detail string go?",
            },
            "document_type_detail": {
                "type": ["string", "null"],
                "description": "TODO: required when document_type == 'other', else null.",
            },
            "conflict_detected": {
                "type": "boolean",
                "description": (
                    "True if stated_total and calculated_total disagree, or if source "
                    "data is otherwise internally inconsistent -- see Task 4.4."
                ),
            },
        },
        # TODO: which of these are genuinely always present in every valid
        # invoice/receipt? Don't mark something required just because it's
        # *usually* there -- that's what causes fabrication on the documents
        # where it's actually missing.
        "required": ["vendor_name", "line_items", "calculated_total", "document_type", "conflict_detected"],
    },
}
