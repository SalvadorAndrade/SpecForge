# SpecForge

AI-native, spec-driven software engineering framework for reusable project initialization with Claude Code and Codex.

**Status:** private, pre-alpha. Sprint 002 closed after authorized PR #3 merge and continuity recovery; Sprint 003 closed after PR #4 and CA-003-10; Sprint 004 closed after PR #5 and CA-004-10. Sprint 005 was administratively closed after the authorized PR #6 squash merge (`6ffe2f2dd58c0a3009d5af6207588db1efb72c0c`) and post-merge continuity; its real-project G3 and dogfooding remain blocked, AC-005 partial, and global progress `UNKNOWN` without an approved denominator. Sprint 006 is **CLOSED administratively** for its adjusted Core scope after authorized PR #7 squash merge (`4851cc50d8a28075fe9e24aa1de5ad6ef629ece8`). The Product Owner reports the architect accepted CA-006-10 after final artifact verification; the current implementer independently recalculated the checkpoint, its 14 reference hashes, and both handoff digests. The PR #7 GitHub review timeline has no formal review submission, so this final acceptance is recorded as PO-reported evidence. Sprint 006 remains administratively closed, not real-G3 closed. AC-002 is accepted functionally with limitations; AC-003 remains partial because Claude Code phases A-receiver and B are `DEFERRED_UNAVAILABLE`; no Claude compatibility is claimed. Sprint 007 is **ACTIVE** on `feature/sprint-007-bootstrap-engine`; its 12 tasks and 100% weight plan are authorized, while acceptance remains pending independent review. Global implementation readiness stays `blocked`, global progress stays `UNKNOWN`, and additional budget is USD 0.

## Purpose and audience
For solo developers, founders, architects and small teams who want repeatable, cost-aware development without rebuilding authentication, deployment, documentation or agent workflows for every product. Supports SaaS, internal systems, websites, APIs, mobile apps and libraries; no mandatory language or cloud provider.

## Local context CLI (Sprint 002)
Requires Git, Python 3.12+ and authorized access to this private repository. The package is for local installation only; it is not published. An isolated installation with pinned dependencies is documented in [Context Engine operations](docs/operations/context-engine.md). Install Claude Code or Codex separately using their official instructions.

```sh
git clone https://github.com/SalvadorAndrade/SpecForge.git
cd SpecForge
```
Open your chosen agent in this directory and ask it to read AGENTS.md and run `specforge restore --json`. The context engine reads local Git/filesystem state only; it does not fetch remote state or restore files. A local Bootstrap Engine implementation is under independent review on the authorized Sprint 007 feature branch; it is not yet accepted or released.

## Intended usage
Clone once; initialize independent projects in separate directories and repositories. Choose name, slug, objective, audience, MVP scope, maturity, budget, visibility, implementer/reviewer, deployment and starter. Evaluate stack and reusable features before approval. Run readiness gate before coding; plan sprint, implement, validate, record evidence, checkpoint and repeat. Upgrade generated projects explicitly using a versioned manifest; never overwrite customizations silently.

Deployment options: local workstation, on-premise, VPS/self-hosted, PaaS, serverless, managed cloud or hybrid. SaaS starters such as [Open SaaS](https://github.com/wasp-lang/open-saas) are candidates, not mandatory dependencies.

## Context engine commands

The initial agent-neutral CLI is available through the console script or `python -m specforge`:

```sh
specforge --version
specforge context status --json
specforge checkpoint --input checkpoint-seed.json --json
specforge restore --json
specforge handoff create --input handoff-seed.json --json
specforge context-audit --json
```

Checkpoint and handoff writes are explicit local operations. Reads do not mutate Git. See the [command and contract reference](docs/operations/context-engine.md).

## Local advisors (Sprint 004)

Sprint 004 added local, deterministic evaluation commands. Inputs use versioned JSON contracts and fixed local catalogs. Recommendations require separate approval and readiness; unknown account costs or component metadata remain unknown. These commands do not provision or connect services, install starters, activate workflows, grant permissions or run remote work.

```sh
specforge advise stack --input evaluation.json --json
specforge advise deployment --input evaluation.json --json
specforge advise starter --input evaluation.json --json
specforge advise architecture --input evaluation.json --json
specforge cicd estimate --input cicd-plan.json --json
specforge cicd audit --input cicd-plan.json --json
specforge ai plan --input ai-task.json --json
```

See [advisor and cost governance contracts](docs/architecture/advisors-and-cost-governance.md) and the [Sprint 004 fixtures](tests/fixtures/sprint-004/).

## Local specifications and progress (Sprint 005)

Sprint 005 delivered local validation and audit commands on `main`. They read versioned JSON contracts; preview is the default for transitions and immutable record writes require `--apply`. Reports do not authenticate people, grant readiness, authorize work, or perform external operations. CA-005-01..10 are accepted for the delivered Core scope after post-merge continuity; real-project G3 remains blocked by historical evidence and transition ancestry constraints.

```sh
specforge spec validate --input spec-records.json --json
specforge trace audit --input evaluation-bundle.json --json
specforge sprint validate --input sprint-plan.json --json
specforge sprint status --input evaluation-bundle.json --json
specforge sprint next --input evaluation-bundle.json --json
specforge sprint transition --input transition-payload.json --json
specforge evidence validate --kind evidence --input evidence-record.json --json
specforge progress --input evaluation-bundle.json --json
specforge readiness evaluate --gate G3 --input evaluation-bundle.json --stage pre_close --json
```

See [Spec Engine, Sprint and Progress contract](docs/architecture/spec-engine.md) for record paths, acceptance semantics, G3 and limitations. Sprint 005 Core scope is accepted; real-project G3 and dogfooding remain blocked by historical evidence limitations.

## Agent interoperability (Sprint 006)

Sprint 006 adds provider-neutral capability records, a single JSON skills catalog, fourteen Core Agent Skills, read-only adapter plans, and inactive MCP candidate evaluation. Canonical skill text is in `skills/core/`; hash-checked project copies are under `.agents/skills/` and `.claude/skills/`. Existing user files are preserved and reported as conflicts. MCP servers are not configured or activated.

```sh
specforge agent describe --agent codex --json
specforge agent doctor --agent claude-code --json
specforge adapter plan --input adapter-request.json --json
specforge adapter audit --input adapter-request.json --json
specforge skills list --json
specforge skills validate --json
specforge skills recommend --input skill-needs.json --json
specforge mcp list --json
specforge mcp evaluate --input mcp-needs.json --json
specforge mcp plan --input mcp-needs.json --json
```

`adapter plan`, `adapter audit` and diagnostics are read-only. The repository-only projection helper requires explicit `--apply`, writes only missing project-scope skill files, and never edits global settings. See [adapter, skills and MCP contract](docs/architecture/agent-adapters-and-skills.md), the [empirical continuity procedures](docs/operations/sprint-006-empirical-tests.md), and [Sprint 006 fixtures](tests/fixtures/sprint-006/). The architect accepted AC-002 for its functional recovery scope after the Product Owner-reported favorable new-ChatGPT recovery on 2026-11-28, with limitations in independent cryptographic verification. DC-036 and revised CA-006-03/08 are PO-approved. Test D's Codex receiver evidence supports same-agent session continuity; Claude-dependent phases A/B remain `DEFERRED_UNAVAILABLE`, and AC-003 remains partial. The architect accepted CA-006-01..09 at 95% before merge; the authorized post-squash continuity condition CA-006-10 was satisfied, completing 100% acceptance for the adjusted Sprint 006 Core scope. Claude Code empirical phases A-receiver and B remain `DEFERRED_UNAVAILABLE`; AC-003 remains partial and no provider parity is claimed. See [Sprint 006 closure evidence](docs/operations/sprint-006-closure-evidence.md).

## Local project bootstrap (Sprint 007 candidate)

The authorized feature branch adds read-only project planning and an explicit, approval-bound local apply. Implemented generators cover Python local automation and React/Vite/TypeScript; a third path archives, but does not integrate or execute, a pinned Next.js SaaS source that is already present locally. Catalog-only stacks and providers do not have generation adapters. The React fixtures are structurally validated only; no Node packages were installed, no build or browser startup was run, and no external starter was available for the empirical fixture. Sprint 007 remains active and acceptance is pending independent architectural review.

```sh
specforge bootstrap catalog validate --json
specforge bootstrap catalog list --json
specforge init --json
specforge init --profile .specforge/bootstrap/profiles/example.json --json
specforge bootstrap plan --input .specforge/bootstrap/profiles/example.json --json
specforge bootstrap validate --input .specforge/bootstrap/plans/example.json --json
specforge bootstrap apply --input .specforge/bootstrap/plans/example.json --approval .specforge/approvals/bootstrap-apply.json --json
```

The wizard, catalogs, plan and validation are read-only; `apply` is a separate local write requiring an approval declaration tied to the exact plan, project and destination plus effective filesystem permission. Bootstrap does not download, install, execute starter code, configure or activate MCP, create remotes, deploy, or publish. See the [operator guide](docs/operations/bootstrap-guide.md), [generated-project guide](docs/operations/generated-project-guide.md), [architecture and limitations](docs/architecture/bootstrap-engine.md), [catalog research](docs/research/sprint-007-catalog-research.md), and [delivery evidence](docs/operations/sprint-007-delivery-evidence.md).

## Planned framework commands (not implemented)
| Command | Purpose |
|---|---|
| /specforge-init | Initialize a named independent project |
| /discover | Define product and requirements |
| /stack-evaluate | Compare stack, deployment and starters |
| /doctor | Check environment and connections |
| /readiness | Validate gates and blockers |
| /cicd-plan | Define proportional testing and budget |
| /cicd-estimate | Estimate CI consumption |
| /cicd-audit | Audit workflows and costs |
| /spec-create | Create traceable specification |
| /sprint-plan | Plan sprint |
| /sprint-run | Execute bounded sprint |
| /sprint-close | Validate evidence and close sprint |
| /status | Show verified progress and blockers |
| /next | Show next action |
| /checkpoint | Framework command wrapper; the standalone CLI command is implemented in Sprint 002 |
| /handoff | Framework command wrapper; the standalone CLI command is implemented in Sprint 002 |
| /restore | Framework command wrapper; the standalone CLI command is implemented in Sprint 002 |
| /agent-switch | Switch implementer with handoff |
| /context-audit | Detect stale context |
| /drift-audit | Compare specs, code and evidence |
| /release | Prepare controlled release |

The slash-prefixed framework commands above remain documentary candidates. Local Context, advisor, Spec, Sprint, Evidence/Review, Progress and G3 operations are delivered on `main` for the Sprint 005 Core scope, with real-project G3 limits documented. Sprint 006 adapter, skills and inactive MCP-selection capabilities are delivered on `main` for the adjusted accepted Core scope. The Sprint 007 Bootstrap implementation is prepared on the authorized feature branch as a candidate for independent review; it is not accepted or released. Its wheel smoke used a fresh venv but reused local dependency packages, the real external-starter fixture remains unavailable, and React projects were inspected structurally without installing or building Node packages. Cross-agent Claude compatibility is not claimed.

## Design principles
Git is authoritative; session memory is replaceable. No coding before applicable gates pass. Progress is weighted and evidence-based. Agent roles are configurable. CI/CD complexity and cost must match risk and maturity. Reuse before build. Local-first capability; remote memory and vector search are optional. No secrets in Git. No paid services or production changes without approval.

## Roadmap and continuity
See [official roadmap](docs/planning/roadmap.md), [approved decisions](docs/architecture/adr/0001-approved-baseline.md), [Sprint 002 plan](docs/planning/sprints/sprint-002.md), [Sprint 003 plan](docs/planning/sprints/sprint-003.md), [Sprint 003 closure evidence](docs/operations/sprint-003-delivery-evidence.md), the [Sprint 004 plan](docs/planning/sprints/sprint-004.md), [scoped readiness](docs/operations/readiness-sprint-004.md) and [delivery evidence](docs/operations/sprint-004-delivery-evidence.md), the [Sprint 005 plan](docs/planning/sprints/sprint-005.md), [Spec Engine contract](docs/architecture/spec-engine.md), and the generated [checkpoint](docs/operations/checkpoint.md). Sprint 002 closed with 95% weighted architectural acceptance and its post-merge continuity condition satisfied. For Sprint 003, 95% is the architect-reported pre-merge weighted acceptance of CA-003-01..09; the remaining CA-003-10 continuity condition was subsequently verified, completing the sprint's defined criteria. Public distribution is not authorized.
See [official roadmap](docs/planning/roadmap.md), [approved decisions](docs/architecture/adr/0001-approved-baseline.md), [Sprint 002 plan](docs/planning/sprints/sprint-002.md), [Sprint 003 plan](docs/planning/sprints/sprint-003.md), [Sprint 003 closure evidence](docs/operations/sprint-003-delivery-evidence.md), the [Sprint 004 plan](docs/planning/sprints/sprint-004.md), [scoped readiness](docs/operations/readiness-sprint-004.md) and [delivery evidence](docs/operations/sprint-004-delivery-evidence.md), the [Sprint 005 plan](docs/planning/sprints/sprint-005.md), [Spec Engine contract](docs/architecture/spec-engine.md), the [Sprint 007 plan](docs/planning/sprints/sprint-007.md), [manual readiness](docs/operations/readiness-sprint-007.md), and the generated [checkpoint](docs/operations/checkpoint.md). Sprint 007 is authorized and active on its feature branch. Public distribution is not authorized.
