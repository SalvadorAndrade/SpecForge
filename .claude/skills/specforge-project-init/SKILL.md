---
name: specforge-project-init
description: "Prepare a project for discovery and a later authorized initialization."
---

# specforge-project-init

## When to use
Collect and validate Discovery, Manifest, decisions and readiness inputs. Do not generate a real project; Bootstrap is outside scope.

## Preconditions
- Follow repository `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, sprint scope and working-tree state.
- Use canonical records and actual CLI commands.

## Procedure
1. Recover the relevant context and verify inputs.
2. Run: `discover --input discovery.json; manifest validate --input manifest.json; readiness evaluate --gate G0 --profile profile.json --discovery discovery.json --manifest manifest.json --json`.
3. Inspect structured results, evidence state, limitations and follow-up.
4. Record only work completed; checkpoint at a meaningful milestone when needed.

## Expected artifacts
Validated readiness report and missing inputs.

## Effects and stop conditions
Local reads and validation only; stop before initialization or external writes.

Read detailed policy on demand: [module contracts](../../../docs/architecture/module-contracts.md), [state and permissions](../../../docs/architecture/state-and-permissions.md), [adapter contract](../../../docs/architecture/agent-adapters-and-skills.md).
