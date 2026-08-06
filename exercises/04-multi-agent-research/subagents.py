"""
Stub subagent functions. Each should return structured findings, not raw
prose -- the coordinator's synthesis step depends on claim/evidence/source/
date being separable fields (Task 5.6).
"""

from coordinator import Finding, SubagentResult


def web_search_agent(subtopic: str, context: str) -> SubagentResult:
    """
    `context` is whatever the coordinator explicitly passed in -- do not
    assume this function has access to anything beyond its arguments.
    Subagents don't inherit coordinator conversation history (Task 1.3).

    TODO: replace with a real web_search call. Return findings as structured
    Finding objects, e.g.:

    Finding(
        claim="AI-assisted music production tools grew 40% YoY in 2025",
        evidence_excerpt="...",
        source="https://example.com/report",
        publication_date="2025-11-02",
    )
    """
    raise NotImplementedError(f"TODO: search agent for subtopic: {subtopic}")


def document_analysis_agent(subtopic: str, documents: list[str]) -> SubagentResult:
    """
    TODO: replace with real document analysis. Same structured-findings
    contract as web_search_agent. Include publication/collection dates in
    findings so temporal differences aren't misread as contradictions
    downstream (Task 5.6).
    """
    raise NotImplementedError(f"TODO: document analysis for subtopic: {subtopic}")
