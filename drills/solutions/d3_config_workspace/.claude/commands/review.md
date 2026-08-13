---
description: Run the team's standard code review checklist against the current diff
---
Review the staged diff against `standards/review-checklist.md`.

Report only:
- correctness bugs
- security issues
- missing error handling on new code paths

Skip style nits — the formatter owns those. For each finding give the
file, the line, the severity, and a concrete suggested fix.
