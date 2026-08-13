"""DRILL D4 — Schema design, semantic validation, retry decisions.

Objectives: 4.3 (tool_use schemas, nullable fields, enum other+detail,
                 tool_choice), 4.4 (validation-retry, retry limits)

Strict schemas eliminate JSON syntax errors. They do nothing about a
document whose line items do not sum to its stated total. That gap is
this drill.

Run:  pytest d4_extraction -q
"""

DOC_TYPES = ["invoice", "purchase_order", "credit_memo", "receipt", "statement"]


def invoice_schema() -> dict:
    """JSON Schema for the extraction tool's input.

    Requirements the tests enforce:
      - "invoice_number" and "line_items" are required
      - "purchase_order_number" is NULLABLE and NOT required — a third of
        real invoices have none, and a required field pressures the model
        into inventing one
      - "document_type" is an enum over DOC_TYPES plus "other" and
        "unclear", paired with a "document_type_detail" string so an
        unanticipated type has somewhere honest to go
      - "stated_total" and "calculated_total" are both present, so the
        extraction itself surfaces arithmetic conflicts
      - "conflict_detected" is a boolean
    """
    # TODO
    raise NotImplementedError


def tool_choice_for(known_document_type: bool) -> dict | str:
    """Pick the tool_choice setting.

    known_document_type False -> the stream is mixed and you have one
        schema per type; the model must call a tool but chooses which.
    known_document_type True  -> metadata extraction must run first;
        force that specific tool.
    """
    # TODO
    raise NotImplementedError


def semantic_validate(extraction: dict) -> list[str]:
    """Return a list of human-readable semantic errors. Empty means clean.

    Check, in this order:
      - line items sum to stated_total (tolerance 0.01); if not, report
        an error mentioning both figures
      - if conflict_detected is True, that is an error to report
      - a currency field, if present, must be a 3-letter uppercase code

    These are the errors a strict schema cannot catch.
    """
    # TODO
    raise NotImplementedError


def should_retry_extraction(errors: list[str], source_text: str, attempts: int,
                            max_attempts: int = 2) -> bool:
    """Decide whether a retry can plausibly succeed.

    Retries fix format and structural errors. They cannot conjure
    information that is not in the source. Return False when:
      - there are no errors
      - the attempt budget is spent
      - every error is of the "absent from source" kind, signalled by an
        error string containing "not present in source"

    Otherwise True.
    """
    # TODO
    raise NotImplementedError


def build_retry_prompt(source_text: str, failed: dict, errors: list[str]) -> str:
    """The retry message must contain all three of: the original document,
    the failed extraction, and the specific validation errors. Sending
    only the errors strips the ground truth needed to correct the value.
    """
    # TODO
    raise NotImplementedError
