---
paths: ["**/*.test.ts", "**/*.test.tsx", "**/*_test.py"]
---
# Testing conventions

Test files live beside the code they cover, so these apply by pattern
rather than by directory.

- One behaviour per test; the name states the behaviour, not the method.
- Use the shared factories in `test/factories`, never inline fixtures.
- Assert on observable output, not internal call counts.
