# SpecForge

AI-native, spec-driven software engineering framework for reusable project initialization with Claude Code and Codex.

**Status:** private, pre-alpha. Sprint 002 is closed after the authorized squash merge of PR #3 and successful post-merge context recovery on `main`. Sprint 003 Discovery and G0/G1/G2 Readiness is closed after the authorized squash merge of PR #4 (`287f31a50fa88c4528dbc979af2bfb292fa062e1`) and successful post-merge continuity verification. Sprint 004 is closed after the Product Owner-authorized squash merge of PR #5 (`47de961f034197e91595b2b67491979d80b3185a`) and successful post-merge continuity recovery. The architect accepted H004-01..H004-07 and CA-004-01..09 with 95% weighted acceptance before merge; after CA-004-10 continuity verification, final acceptance is 100%. The architectural review was static and read-only; the implementer ran the 159-test suite and verified checkpoint hashes separately. Sprint 005 remains active on `feature/sprint-005-specs-sprints-progress` and PR #6 Draft. The local Spec, Sprint, Evidence/Review, Progress and G3 engines are under H005-01..H005-08 remediation; the 200-test suite passes, while current real-record dogfooding is blocked and emits no progress metrics. Independent architectural acceptance remains pending. Global implementation readiness remains blocked. Sprint 006 is `NOT_STARTED` and unauthorized.

## Purpose and audience
For solo developers, founders, architects and small teams who want repeatable, cost-aware development without rebuilding authentication, deployment, documentation or agent workflows for every product. Supports SaaS, internal systems, websites, APIs, mobile apps and libraries; no mandatory language or cloud provider.

## Local context CLI (Sprint 002)
Requires Git, Python 3.12+ and authorized access to this private repository. The package is for local installation only; it is not published. An isolated installation with pinned dependencies is documented in [Context Engine operations](docs/operations/context-engine.md). Install Claude Code or Codex separately using their official instructions.

```sh
git clone https://github.com/SalvadorAndrade/SpecForge.git
cd SpecForge
```
Open your chosen agent in this directory and ask it to read AGENTS.md and run `specforge restore --json`. The context engine reads local Git/filesystem state only; it does not fetch remote state or restore files. This is not an installable project generator.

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

The Sprint 005 branch adds local validation and audit commands. They read versioned JSON contracts; preview is the default for transitions and immutable record writes require `--apply`. Reports do not authenticate people, grant readiness, authorize work, or perform external operations.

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

See [Spec Engine, Sprint and Progress contract](docs/architecture/spec-engine.md) for record paths, acceptance semantics, G3 and limitations. These capabilities remain pending independent architectural review.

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

The slash-prefixed framework commands above remain documentary candidates. Local Context and advisor CLI operations are implemented; the Spec/Sprint/Progress family shown above is implemented on the authorized Sprint 005 branch and remains pending independent review. Empirical cross-agent adapter compatibility is still pending; this sprint does not launch another agent.

## Design principles
Git is authoritative; session memory is replaceable. No coding before applicable gates pass. Progress is weighted and evidence-based. Agent roles are configurable. CI/CD complexity and cost must match risk and maturity. Reuse before build. Local-first capability; remote memory and vector search are optional. No secrets in Git. No paid services or production changes without approval.

## Roadmap and continuity
See [official roadmap](docs/planning/roadmap.md), [approved decisions](docs/architecture/adr/0001-approved-baseline.md), [Sprint 002 plan](docs/planning/sprints/sprint-002.md), [Sprint 003 plan](docs/planning/sprints/sprint-003.md), [Sprint 003 closure evidence](docs/operations/sprint-003-delivery-evidence.md), the [Sprint 004 plan](docs/planning/sprints/sprint-004.md), [scoped readiness](docs/operations/readiness-sprint-004.md) and [delivery evidence](docs/operations/sprint-004-delivery-evidence.md), the [Sprint 005 plan](docs/planning/sprints/sprint-005.md), [Spec Engine contract](docs/architecture/spec-engine.md), and the generated [checkpoint](docs/operations/checkpoint.md). Sprint 002 closed with 95% weighted architectural acceptance and its post-merge continuity condition satisfied. For Sprint 003, 95% is the architect-reported pre-merge weighted acceptance of CA-003-01..09; the remaining CA-003-10 continuity condition was subsequently verified, completing the sprint's defined criteria. Public distribution is not authorized.
