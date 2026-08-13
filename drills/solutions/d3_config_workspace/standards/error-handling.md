# Error handling

- Never swallow an exception without logging the cause.
- Distinguish transient from permanent failures at the boundary; callers
  need to know whether a retry can help.
- Return structured errors, not strings.
