---
paths: ["terraform/**/*"]
---
# Terraform conventions

- Every resource carries `owner`, `env`, and `cost-center` tags.
- Module sources are pinned to a tag, never to a branch.
- No inline credentials; read from the secrets provider.
