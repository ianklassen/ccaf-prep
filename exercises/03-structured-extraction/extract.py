"""
Extraction pipeline using tool_use for guaranteed structured output.

Requires: pip install anthropic
Set ANTHROPIC_API_KEY in your environment to actually run this.
"""

import json
import os

import anthropic

from schema import EXTRACT_INVOICE_TOOL
from validate import semantic_validate

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

# TODO (README step 5): add 2-4 few-shot examples here for one ambiguous case,
# e.g. distinguishing inline-citation-style line items from a tabular
# bibliography-style layout. Few-shot examples generalize judgment to novel
# patterns better than more prose instruction (Task 4.2).
FEW_SHOT_NOTE = """
TODO: add few-shot examples to this prompt, e.g.:

Example: a document lists costs inline in a paragraph rather than a table.
  Input: "Consulting: $500. Materials: $200. Total due: $700."
  Correct extraction: line_items=[{description: "Consulting", amount: 500},
  {description: "Materials", amount: 200}], calculated_total=700
"""

SYSTEM_PROMPT = f"""Extract structured invoice/receipt data from the document.
Use null for any field not present in the source. Never fabricate a value to
satisfy a field that isn't actually stated. {FEW_SHOT_NOTE}"""


def extract(document_text: str, tool_choice: str = "any") -> dict:
    """
    TODO (README step 2): decide when tool_choice should be "auto", "any", or
    a forced {"type": "tool", "name": "extract_invoice_data"}.

    - "auto": model may return text instead of calling the tool. Rarely what
      you want in an extraction pipeline.
    - "any": model must call a tool, but can choose which if multiple exist.
      Use when document type is unknown and you have multiple schemas.
    - forced: guarantees this specific tool runs, e.g. to force metadata
      extraction before an enrichment step.
    """
    tool_choice_param = (
        {"type": "any"} if tool_choice == "any"
        else {"type": "tool", "name": "extract_invoice_data"} if tool_choice == "forced"
        else {"type": "auto"}
    )

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        tools=[EXTRACT_INVOICE_TOOL],
        tool_choice=tool_choice_param,
        messages=[{"role": "user", "content": document_text}],
    )

    for block in response.content:
        if block.type == "tool_use":
            return block.input

    raise ValueError("Model did not call the extraction tool")


def extract_with_retry(document_text: str, max_retries: int = 2) -> dict:
    """
    TODO (README step 4): validation-retry loop.

    On semantic_validate failure, append a follow-up message that includes:
    the original document, the failed extraction, and the specific validation
    error(s) -- then re-call extract(). Track which errors are format/
    structural (worth retrying) vs. information genuinely absent from the
    source (retrying won't help -- Task 4.4).
    """
    result = extract(document_text)

    for attempt in range(max_retries):
        errors = semantic_validate(result)
        if not errors:
            return result

        # TODO: distinguish retryable vs. not. If every error is
        # "info absent from source," stop retrying and return with
        # conflict_detected/nulls as-is rather than looping uselessly.
        print(f"Attempt {attempt + 1} validation errors: {errors}")

        # TODO: build the retry prompt including original doc + failed
        # extraction (json.dumps(result)) + errors, then re-call extract().
        break

    return result


if __name__ == "__main__":
    with open("sample_docs/doc1_narrative.txt") as f:
        doc = f.read()
    print(json.dumps(extract_with_retry(doc), indent=2))
