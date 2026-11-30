---
name: specforge-drift-auditor
description: "Audit deterministic reference, hash, state and context drift."
---

# specforge-drift-auditor

## When to use
Use existing traceability, context and evidence validators. Compare linked revisions only.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `trace audit --input evaluation-bundle.json --json; context-audit --json; evidence validate --input evidence.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Findings with exact references and validity impacts.

## Effects and stop conditions
Do not claim advanced semantic code/spec drift detection.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
