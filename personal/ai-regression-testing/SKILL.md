---
name: ai-regression-testing
description: Design risk-appropriate regression tests for AI-assisted changes and bugs, using independent behavior expectations and checking relevant execution paths.
metadata:
  origin: ECC
---

# AI Regression Testing

Implementation and review can share incorrect assumptions. Derive expected behavior independently from the requirement, public contract, or a trusted example, and test observable outcomes. Follow project rules, authorized scope, and the applicable formal review policy.

## Workflow

1. Identify the changed behavior or defect, its affected callers, and the relevant execution boundaries. Choose tests proportionate to risk and project requirements; do not add infrastructure solely for a generic example.
2. For a bug fix, reproduce the defect with a focused test before the fix when practical. For new or changed high-risk behavior, derive acceptance cases even without a previously observed bug.
3. Exercise each applicable path against the independently defined contract, including sandbox versus production or feature flags when relevant. Assert presence, nullability and value shape separately where the contract distinguishes them; use nonempty fixtures when a loop would otherwise pass vacuously.
4. Check realistic failure and state transitions: required selected fields, stale UI state, failed optimistic updates and reconciliation, as applicable. Avoid overwriting concurrent successful changes with a stale rollback snapshot.
5. Run the relevant project checks and report their actual results and boundaries. A mock or sandbox test does not establish database, production, or integration behavior; self-review does not substitute for tests. Honor configured coverage gates.

For UI behavior dependent on layout, refresh persistence, or keyboard focus, exercise the actual page when feasible and distinguish browser observations from component-test results. Report inaccessible behavior as unverified; use `browser-grid-acceptance` for applicable list and grid interactions when available.

For a concrete Vitest/Next.js sandbox API example, response-contract checks, and failure-state patterns, read [sandbox API examples](references/sandbox-api-examples.md) only when relevant. Adapt examples to the actual project; they are not mandatory commands or permission to change configuration.
