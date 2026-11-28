---
name: specforge-checkpoint
description: "Persist a meaningful work milestone using Context Engine."
---

# specforge-checkpoint

## When to use
Record completed work, actual evidence, blockers, constraints and next action. Avoid transcripts and future work claims.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `checkpoint --input checkpoint-seed.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Immutable local checkpoint and updated pointer/report.

## Effects and stop conditions
Persistence is explicit; no commit or push is implicit and checkpoint grants no permission.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
