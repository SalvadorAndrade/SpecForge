---
name: specforge-progress-tracker
description: "Calculate implementation, verified and accepted progress."
---

# specforge-progress-tracker

## When to use
Use approved scope and canonical records; preserve UNKNOWN when denominator or valid evidence is missing.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `progress --input evaluation-bundle.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Reproducible metrics with denominator, evidence validity and blockers.

## Effects and stop conditions
Do not edit percentages or infer acceptance from task activity.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
