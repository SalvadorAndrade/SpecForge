---
name: specforge-sprint-manager
description: "Validate sprint scope, inspect progress and identify a next task."
---

# specforge-sprint-manager

## When to use
Use the Sprint Engine and approved plan. Transitions default to preview; never execute a selected task.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `sprint validate --input sprint.json --json; sprint status --input bundle.json --json; sprint next --input bundle.json --json; sprint transition --input event.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Derived state, transition preview or next-task recommendation.

## Effects and stop conditions
Selection is not authorization; do not start autonomous loops.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
