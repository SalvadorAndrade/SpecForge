---
name: specforge-stack-advisor
description: "Compare technology stack candidates against project needs."
---

# specforge-stack-advisor

## When to use
Use the versioned candidate catalog; preserve UNKNOWN evidence and compatibility limits.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `advise stack --input evaluation.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Deterministic comparison and evidence gaps.

## Effects and stop conditions
Recommendation is not approval; do not add dependencies or choose automatically.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
