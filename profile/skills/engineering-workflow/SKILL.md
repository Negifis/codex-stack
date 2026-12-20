---
name: engineering-workflow
description: Establish ownership, contracts and evidence for non-trivial engineering changes. Team Mode owns orchestration.
---

Derive observable acceptance criteria. Inspect the owning code, contracts, affected tests and integration points before editing. Preserve unrelated dirty work. Fix the owning layer with the smallest complete change; preserve diagnostics, error semantics, data and public contracts.

Resolve routine unknowns from the current code, executable behavior, repository guidance and relevant decision history. Batch independent read-only probes, follow the strongest lead to the owning contract, and stop exploration when it can no longer change the decision. If a route fails at the same cause twice, use a different source of evidence and continue work that does not depend on the blocker. Ask the user when authority or a material product decision is missing.

Use `team-mode` for delegation, review and scoped refinement. This skill adds no agent chain, model routing or approval gate. Use `development-verification` for candidate-specific checks and `root-cause-engineering` for failures. Use relevant domain skills and live browser evidence for user-facing changes.

Tests reflect independently established requirements, not convenient current output. Prove a regression test fails before the fix and passes afterward. Never weaken assertions, fixtures, type safety or checks to hide defects. Self-review the final diff and report actual results and unresolved acceptance criteria.
