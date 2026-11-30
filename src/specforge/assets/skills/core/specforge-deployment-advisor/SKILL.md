---
name: specforge-deployment-advisor
description: "Evaluate deployment options against project constraints."
---

# specforge-deployment-advisor

## When to use
Evaluate named candidates and verified requirements; deployment may remain undecided or not applicable.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `advise deployment --input evaluation.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Options, compatibility, cost uncertainty and review needs.

## Effects and stop conditions
Do not create services, connect accounts or treat unknown cost as zero.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
