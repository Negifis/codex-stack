---
name: production-quality-guard
description: Select and verify static security, secret-handling and correctness checks for security-sensitive code, dependencies and release candidates when project policy or the change warrants them.
---

# Production quality checks

Honor project checks and applicable release requirements. Inspect the affected trust boundaries, dependencies, error paths and environment. Use the repository's configured local scanner or approved CI when a scan is required. Restrict findings and evidence to the relevant scope. Keep credentials and confidential client data out of external tools and logs.

Verify material findings along their actual affected path and fix them at the owning layer while preserving the user's workflow. Use development-verification for candidate evidence and Team Mode for review and closure. Record any unavailable required scan with its actual failure and effect on acceptance.
