---
name: specforge-starter-advisor
description: "Compare reuse, starter and from-scratch options."
---

# specforge-starter-advisor

## When to use
Check source, revision, license, compatibility, security, included features and cost evidence.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `advise starter --input evaluation.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Candidate comparison with provenance and unknowns.

## Effects and stop conditions
Do not download, install, execute or incorporate third-party code.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
