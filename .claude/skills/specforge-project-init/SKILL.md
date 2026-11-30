---
name: specforge-project-init
description: "Prepare a project for discovery and a later authorized initialization."
---

# specforge-project-init

## When to use
Prepare an independent local project through SpecForge's Bootstrap workflow. Use this skill to collect Discovery inputs, inspect candidate stacks and components, preview a deterministic plan, and apply only after separate plan-bound approval.

## Preconditions
- Follow the master repository's `AGENTS.md` and [CACCP](../../../context/protocols/continuity.md).
- Confirm the authorized repository, branch, scope, working-tree state, project identity and destination.
- Treat profiles, recommendations, readiness and approval declarations as separate records. None alone grants permission.
- Use only commands reported by the installed/local CLI and canonical JSON catalogs.

## Procedure
1. Recover and verify the relevant context. Reuse an existing valid Discovery brief when available.
2. Run `specforge init --json` for the bounded interactive wizard or `specforge init --profile <project-profile.json> --json` for a profile already inside the authorized checkout.
3. Inspect the returned plan, compatibility findings, pre-generation G0 result, post-generation G1/G2 pending state, exact destination, conflicts, effects, approvals, budget and digests.
4. To revalidate a saved plan, run `specforge bootstrap validate --input <bootstrap-plan.json> --json`.
5. Stop if the plan is stale, incompatible, incomplete, conflicts with user files, requires unresolved external effects, or depends on unknown rights or cost.
6. Apply only when the project owner has provided a currently valid approval bound to the exact plan digest, project, destination and operation, and the host grants the required local write permission: `specforge bootstrap apply --input <bootstrap-plan.json> --approval <approval.json> --json`.
7. Review the generated manifest, lock, file ownership, setup instructions and limitations. Verify `specforge restore --json`, `specforge context-audit --json` and `specforge handoff show <id> --json` in the generated project.
8. Record only work actually performed. Checkpoint at meaningful milestones; do not commit, publish, install, deploy or activate MCP unless separately authorized.

## Expected artifacts
For planning: a read-only Bootstrap Plan and explicit findings. For an approved local apply: an independent project with its own identity, manifest, lockfile, selected governance resources and local Context Engine artifacts. Generated source is structural until dependency resolution, build, startup and functional behavior are separately executed.

## Effects and stop conditions
Wizard, catalog inspection, planning and validation are read-only. Apply is a separate `LOCAL_WRITE`. No downloads, dependency installation, scripts, workflows, MCP activation, infrastructure, remote creation, deployment or publishing occur. Cancel the wizard with `cancel`, `quit` or `q` at any prompt. Stop on missing approval, changed plan input, destination conflict, unsafe path, unknown mandatory compatibility, or unverified positive expenditure.

Read details on demand: [Bootstrap architecture](../../../docs/architecture/bootstrap-engine.md), [operator guide](../../../docs/operations/bootstrap-guide.md), [generated-project guide](../../../docs/operations/generated-project-guide.md), [module contracts](../../../docs/architecture/module-contracts.md), and [state and permissions](../../../docs/architecture/state-and-permissions.md).
