# SpecForge

AI-native, spec-driven software engineering framework for reusable project initialization with Claude Code and Codex.

**Status:** private, pre-alpha. Sprint 002 is closed after the authorized squash merge of PR #3 and successful post-merge context recovery on `main`. Sprint 003 Discovery and G0/G1/G2 Readiness has been squash-merged from PR #4 (`287f31a50fa88c4528dbc979af2bfb292fa062e1`); final post-merge continuity verification is in progress. Global implementation readiness remains blocked. Sprint 004 has not started and no Sprint 004 planning is included in this closure.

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

The remaining framework command syntax and adapter capabilities remain documentary candidates; empirical compatibility validation is scheduled for Sprint 006. The context CLI is not an agent adapter and does not launch another agent.

## Design principles
Git is authoritative; session memory is replaceable. No coding before applicable gates pass. Progress is weighted and evidence-based. Agent roles are configurable. CI/CD complexity and cost must match risk and maturity. Reuse before build. Local-first capability; remote memory and vector search are optional. No secrets in Git. No paid services or production changes without approval.

## Roadmap and continuity
See [official roadmap](docs/planning/roadmap.md), [approved decisions](docs/architecture/adr/0001-approved-baseline.md), [Sprint 002 plan](docs/planning/sprints/sprint-002.md), [Sprint 003 plan](docs/planning/sprints/sprint-003.md), [Sprint 003 closure evidence](docs/operations/sprint-003-delivery-evidence.md), the [Discovery and Readiness contract](docs/architecture/discovery-readiness.md), its [local CLI guide](docs/operations/discovery-readiness.md), and the generated [checkpoint](docs/operations/checkpoint.md). Sprint 002 closed with 95% weighted architectural acceptance and the post-merge continuity condition satisfied. Sprint 003 has 95% weighted architectural acceptance; CA-003-10 remains conditional on the final post-merge continuity check. Public distribution is not authorized.
