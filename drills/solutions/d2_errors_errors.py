"""Reference solution — D2 structured errors."""
TRANSIENT, VALIDATION, BUSINESS, PERMISSION = "transient", "validation", "business", "permission"
CATEGORIES = {TRANSIENT, VALIDATION, BUSINESS, PERMISSION}


def tool_error(category, message, *, customer_message=None, details=None):
    if category not in CATEGORIES:
        raise ValueError(f"unknown error category: {category!r}")
    payload = {
        "isError": True,
        "errorCategory": category,
        "isRetryable": category == TRANSIENT,
        "message": message,
    }
    if customer_message is not None:
        payload["customerMessage"] = customer_message
    if details is not None:
        payload["details"] = details
    return payload


def empty_result(query, *, note=None):
    payload = {"isError": False, "isEmpty": True, "results": [], "query": dict(query)}
    if note:
        payload["note"] = note
    return payload


def should_retry(response, attempts_so_far, max_attempts=3):
    if not response.get("isError"):
        return False
    if not response.get("isRetryable"):
        return False
    return attempts_so_far < max_attempts


def subagent_report(successes, failures, attempted):
    if failures and successes:
        status = "partial"
    elif failures:
        status = "failed"
    else:
        status = "ok"
    return {"status": status, "results": list(successes), "errors": list(failures), "attempted": attempted}
