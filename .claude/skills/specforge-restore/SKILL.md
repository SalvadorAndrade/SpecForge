---
name: specforge-restore
description: "Recover repository context from a current or historical checkpoint."
---

# specforge-restore

## When to use
Follow CACCP: verify repository, branch, HEAD, pointer digest and references; distinguish executed, verified, reported and pending evidence.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `restore --json; context-audit --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Recovered context and integrity status.

## Effects and stop conditions
Read only; never roll back files or Git state.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
