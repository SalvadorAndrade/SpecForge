---
name: specforge-readiness
description: "Evaluate a project readiness gate and explain its result."
---

# specforge-readiness

## When to use
Use canonical profiles and inputs. Separate gate status from approval and effective permissions.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `readiness evaluate --gate G0 --profile profile.json --discovery discovery.json --manifest manifest.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Gate report, requirements and blockers.

## Effects and stop conditions
Read only; READY does not authorize implementation, deployment, publication or merge.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
