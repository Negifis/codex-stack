---
name: development-verification
description: Select sufficient candidate-specific verification evidence and handle failures. Team Mode owns review and completion routing.
---

Define the intended outcome, affected boundaries, observable acceptance criteria and checks that can establish them. Small documentation/configuration changes need relevant deterministic validation. Ordinary development needs affected tests and relevant static checks. Security, auth, migrations, public contracts, release and distributed concurrency need necessary integration/runtime evidence. Team Mode decides and owns the independent review; this skill never creates a second review gate.

For substantive behavior, connect each acceptance criterion to a normal entry point, the necessary starting state, the action and an observable expected result. Keep the exact invocation and actual evidence in the existing check record or checkpoint. A command starting, an artifact existing, or an agent reporting completion only establishes that fact. When evidence is missing, run the smallest authorized check that can establish the criterion or record the concrete dependency that prevents it.

Choose checks for the actual change: backend contracts, error states and relevant HTTP flows; frontend tests/build and browser states; infrastructure syntax/dry-run, exact target, rollback and smoke; database compatibility/data preservation; bugs original reproduction and edge cases. Honor project-required checks. Run a broad suite once when warranted and repeat only checks affected by new edits or failures.

Investigate every reported failure at its owning layer. Fix candidate regressions and in-scope failures before completion. Keep pre-existing or out-of-scope repairs separate and record the owning issue/handoff with the exact command and base-revision evidence. Re-enable disabled checks; never weaken or suppress tests, lint, types, build or CI to obtain green output. An unavailable check is a named limitation, never a pass.

Record each check's command/parameters, result and relevant code, dependency and environment inputs. Its evidence stays valid when those inputs stay unchanged; unrelated edits or a no-edit review do not invalidate it. Share these results with reviewers and completion gates. After a fix rerun the affected check and required adjacent regressions; broaden only for a concrete new risk, failure or release requirement.

Completion requires the actual outcome, integration evidence, passing necessary checks, a main-agent self-review, resolution of material review defects and truthful reporting of every blocker. Establish that existing evidence is still valid for the final candidate, then finish. Do not claim a static check proves a live runtime or authenticated UI outcome. Team Mode owns the finite review/completion process.
