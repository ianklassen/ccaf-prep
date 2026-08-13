"""DRILL D2 — Structured MCP error responses.

Objectives: 2.2 (error categories, isRetryable, empty vs failure),
            5.3 (local recovery, propagating partial results)

A uniform "Operation failed" leaves the agent guessing: it retries
business-rule rejections forever and gives up instantly on transient
blips. Build the error contract that lets it decide correctly.

Four categories:
    transient   — timeouts, 5xx, service unavailable        retryable
    validation  — malformed input the caller can fix        not retryable
    business    — policy said no                            not retryable
    permission  — caller is not allowed                     not retryable

Also implement the distinction that trips people up: a query that
succeeded and matched nothing is NOT an error.

Run:  pytest d2_errors -q
"""

TRANSIENT = "transient"
VALIDATION = "validation"
BUSINESS = "business"
PERMISSION = "permission"


def tool_error(category: str, message: str, *, customer_message: str | None = None,
               details: dict | None = None) -> dict:
    """Build an MCP-style error payload.

    Must return a dict with:
        isError        True
        errorCategory  one of the four constants above
        isRetryable    True only for transient
        message        the human-readable description passed in
    Optional:
        customerMessage  safe-to-surface wording for business errors
        details          structured extras

    Raise ValueError on an unknown category — a typo'd category silently
    becoming non-retryable is worse than a loud failure.
    """
    # TODO
    raise NotImplementedError


def empty_result(query: dict, *, note: str | None = None) -> dict:
    """A successful query that matched nothing.

    This is NOT an error. Must return isError False, an explicit marker
    that the result set is empty, and echo the query so the agent can
    tell 'no orders exist' from 'the index was unreachable'.
    """
    # TODO
    raise NotImplementedError


def should_retry(response: dict, attempts_so_far: int, max_attempts: int = 3) -> bool:
    """Decide whether the agent should retry.

    True only when the response is an error, is marked retryable, and the
    attempt budget is not yet spent. An empty result is never retried.
    """
    # TODO
    raise NotImplementedError


def subagent_report(successes: list, failures: list, attempted: str) -> dict:
    """What a subagent hands back to the coordinator.

    Never silently swallow failures, and never throw away successes
    because of one failure. Must include:
        status        "ok" | "partial" | "failed"
        results       the successes
        errors        the failures
        attempted     what the subagent was trying to do

    status is "ok" with no failures, "failed" with no successes, and
    "partial" when there is some of each.
    """
    # TODO
    raise NotImplementedError
