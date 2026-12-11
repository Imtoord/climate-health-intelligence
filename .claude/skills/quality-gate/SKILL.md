---
name: quality-gate
description: Review changes, execute deterministic tests and record actual outcomes before proposing a PR.
---
Run npm test, inspect failures and verify both language modes and provider failure cases. Do not report unexecuted checks as passing. Keep main unchanged and do not deploy or issue real alerts.
