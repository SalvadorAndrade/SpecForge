# SpecForge

AI-native, spec-driven software engineering framework for reusable project initialization with Claude Code and Codex.

**Status:** design baseline, pre-alpha. No executable framework or custom commands are implemented yet. Private repository.

## Purpose and audience
For solo developers, founders, architects and small teams who want repeatable, cost-aware development without rebuilding authentication, deployment, documentation or agent workflows for every product. Supports SaaS, internal systems, websites, APIs, mobile apps and libraries; no mandatory language or cloud provider.

## Installation today
Requires Git and authorized access to this private repository. Install Claude Code or Codex separately using their official instructions.

```sh
git clone https://github.com/SalvadorAndrade/SpecForge.git
cd SpecForge
```
Open your chosen agent in this directory and ask it to read AGENTS.md and docs/operations/checkpoint.md when available. This is a design repository, not yet an installable generator.

## Intended usage
Clone once; initialize independent projects in separate directories and repositories. Choose name, slug, objective, audience, MVP scope, maturity, budget, visibility, implementer/reviewer, deployment and starter. Evaluate stack and reusable features before approval. Run readiness gate before coding; plan sprint, implement, validate, record evidence, checkpoint and repeat. Upgrade generated projects explicitly using a versioned manifest; never overwrite customizations silently.

Deployment options: local workstation, on-premise, VPS/self-hosted, PaaS, serverless, managed cloud or hybrid. SaaS starters such as [Open SaaS](https://github.com/wasp-lang/open-saas) are candidates, not mandatory dependencies.

## Planned commands (not implemented)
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
| /checkpoint | Persist incremental state |
| /handoff | Transfer session or agent context |
| /restore | Recover current context |
| /agent-switch | Switch implementer with handoff |
| /context-audit | Detect stale context |
| /drift-audit | Compare specs, code and evidence |
| /release | Prepare controlled release |

Command syntax and adapter capabilities remain documentary candidates; empirical compatibility validation is scheduled for Sprint 006. A future standalone CLI may expose equivalent commands. The approved runtime baseline is Python 3.12+; CLI and modules are not implemented.

## Design principles
Git is authoritative; session memory is replaceable. No coding before applicable gates pass. Progress is weighted and evidence-based. Agent roles are configurable. CI/CD complexity and cost must match risk and maturity. Reuse before build. Local-first capability; remote memory and vector search are optional. No secrets in Git. No paid services or production changes without approval.

## Roadmap and continuity
See [official roadmap](docs/planning/roadmap.md), [approved decisions](docs/architecture/adr/0001-approved-baseline.md) and [checkpoint](docs/operations/checkpoint.md). First milestone: research and approved architecture, not a functional release. Public license selection is deferred until after Core validation via Numera MX; the repository is private and public distribution is not authorized.
