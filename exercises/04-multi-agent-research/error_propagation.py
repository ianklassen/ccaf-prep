"""
Simulated subagent timeout, for practicing structured error propagation
(Task 5.3).

Anti-patterns the exam calls out explicitly -- don't do these:
  - generic error status ("search unavailable") that hides context
  - silently suppressing the error (returning empty results marked success)
  - terminating the entire pipeline on one subagent's failure
"""

from coordinator import SubagentResult


def simulate_timeout(subtopic: str, attempted_query: str, partial_results: list) -> SubagentResult:
    """
    TODO: build the structured error context a coordinator needs to make an
    intelligent recovery decision -- not just "it failed."

    Should include at minimum:
      - failure type (e.g. "timeout")
      - the query that was attempted
      - any partial results gathered before the failure
      - whether this is retryable

    Compare to sample Question 8's correct answer: return structured error
    context including failure type, attempted query, partial results, and
    potential alternatives -- not a generic status, not a silently-empty
    "success", and don't propagate an unhandled exception that kills the
    whole workflow.
    """
    error_context = {
        "failure_type": "TODO",
        "attempted_query": attempted_query,
        "partial_results": partial_results,
        "is_retryable": True,  # TODO: is this actually always true for a timeout?
        "alternative_approaches": ["TODO: e.g. narrower query, different source"],
    }
    return SubagentResult(subtopic=subtopic, error=error_context)


if __name__ == "__main__":
    result = simulate_timeout(
        subtopic="AI in music production",
        attempted_query="AI music production tools 2026 growth statistics",
        partial_results=[],
    )
    print(result)
    # TODO: feed this into coordinator.synthesize() alongside successful
    # results and confirm coverage_gaps captures it without halting the run.
