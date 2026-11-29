---
name: specforge-cicd-manager
description: "Estimate CI/CD consumption and audit a proposed plan."
---

# specforge-cicd-manager

## When to use
Use canonical governance inputs and preserve shared quota, SKU, storage and authorization uncertainty.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `cicd estimate --input cicd-plan.json --json; cicd audit --input cicd-plan.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Scenario estimate or baseline/proposed change matrix.

## Effects and stop conditions
No workflow edits or remote runs; a plan does not authorize spend.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
