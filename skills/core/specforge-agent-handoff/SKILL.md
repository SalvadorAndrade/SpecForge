---
name: specforge-agent-handoff
description: "Prepare a neutral handoff to another session or agent."
---

# specforge-agent-handoff

## When to use
Persist a valid checkpoint, then identify logical recipient, exact scope, restrictions and next step.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `handoff create --input handoff-seed.json --json; handoff show HANDOFF_ID --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Integrity-checked handoff linked to a checkpoint.

## Effects and stop conditions
Handoff conveys context only; it grants no permissions and does not launch an agent.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
