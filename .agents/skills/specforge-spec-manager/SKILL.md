---
name: specforge-spec-manager
description: "Validate requirements, specifications and their acceptance catalog."
---

# specforge-spec-manager

## When to use
Keep project scope and revisions explicit; use the canonical Spec Engine and traceability audit.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `spec validate --input spec-records.json --json; trace audit --input evaluation-bundle.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Structural validation and relationship findings.

## Effects and stop conditions
Presence in Git does not imply approval or satisfaction.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
