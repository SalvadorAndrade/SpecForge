---
name: specforge-discovery
description: "Collect and validate a partial project Discovery brief."
---

# specforge-discovery

## When to use
Use the Discovery Engine to identify missing, contradictory and non-waivable inputs.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `discover --input discovery.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Structured report with missing inputs and questions.

## Effects and stop conditions
Do not invent answers or treat completion as implementation authorization.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
