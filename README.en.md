# SpecForge

> [Versión en español](README.md)
>
> **Specify. Build. Verify. Continue.**
>
> *Spec-driven engineering for human and AI collaboration.*

![SpecForge mark](assets/brand/specforge-mark.svg)
![SpecForge social preview](assets/brand/specforge-social-preview.jpg)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![v0.1.0 pre-alpha](https://img.shields.io/badge/release-v0.1.0%20pre--alpha-orange)](https://github.com/SalvadorAndrade/SpecForge/releases/tag/v0.1.0)
[![MIT License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

SpecForge is a reusable, local-first framework for initializing web and related projects, preserving their context and evidence, and governing development work. It brings together Discovery, a Project Manifest, readiness checks, explicit Bootstrap, sprint-based execution and continuity across sessions. It is designed especially for iterative work with AI coding agents.

## Why SpecForge exists

Every project repeats decisions, structure, documentation, controls and working agreements. Repeating setup takes time; reconstructing decisions later takes more.

SpecForge was created to initialize projects faster, reduce repeated setup, preserve continuity between sessions and agents, and improve governance and traceability. It is intended to be a reusable foundation for real projects such as Numera MX; Numera MX has not been initialized.

## Who it helps

- Solo builders and developers creating products.
- Technical product managers and architects.
- Small teams that need a repeatable process.
- Developers using Codex, Claude Code or other agents.
- People who want a governed project foundation instead of starting from scratch each time.

## Core capabilities

| Capability | Purpose |
|---|---|
| Discovery and Project Manifest | Record project purpose, scope, constraints, context and decisions. |
| Readiness | Evaluate gates and explain missing evidence; `READY` does not grant permission. |
| Reusable approvals | Verify OpenSSH signatures over material sprint scope; v1 remains a declaration without upgraded authenticity. |
| Permission evidence | Observe local or available GitHub permission data without writing, granting ACLs or executing the operation. |
| Bootstrap | Prepare a reproducible plan and, after explicit approval, materialize local profiles or import a reviewed starter. |
| Specifications and sprints | Relate requirements, criteria, tasks, validations and evidence while preserving transition history. |
| Advisors and governance | Compare stacks and deployment options; estimate AI and CI/CD costs while exposing uncertainty. |
| Skills and adapters | Describe agent capabilities and provide reusable instructions without coupling Core to one provider. |
| Continuity | Persist verifiable checkpoints and handoffs through Git and Context Engine. |

SpecForge is local-first, stack-agnostic, deployment-agnostic and agent-agnostic. Versioned JSON is the canonical structured format; Git and the local filesystem provide persistence. Bootstrap does not deploy, activate MCP or automatically execute imported code.

## How it works

```mermaid
flowchart TD
    A[Project idea] --> B[Discovery]
    B --> C[Project Manifest]
    C --> D[Readiness gates]
    D --> E[Bootstrap plan]
    E --> F[Approval]
    F --> G[Bootstrap apply]
    G --> H[Generated project]
    H --> I[Checkpoint and handoff]
    I --> J[Sprint work]
```

A plan is a reviewable proposal, not authorization. `Bootstrap Apply` retains its local controls and explicit scope. For G1/G2, a v2 approval is verified only with a signature, protected trust policy and exact request; v1 remains under review when authenticity is required. Gates never execute operations or grant permission.

## Approvals and gate resolution

A Product Owner can sign one material sprint/task scope and reuse it for every covered routine activity; the sprint approval is not repeated per task. The digest includes project, repository, executor, operations, destination, budget and restrictions; it is not bound to an immutable HEAD, so routine commits do not invalidate it. A material scope change requires a new approval. Merge, release, production, destructive operations, security-risk acceptance and spending require fresh single-operation approval.

Verification uses OpenSSH `ssh-keygen -Y sign/verify`, with no custom cryptography or new Python dependency. The private key remains with its owner; public keys and trust policy must live outside the repository and outside the agent/process write boundary. This version observes the local principal as `uid:<n>` and cannot distinguish agent sessions. GitHub identity can be queried through `gh`, but general roles, token scopes and branch rules may not establish effective permission; unknown results remain `NEEDS_REVIEW`.

`READY` describes satisfied gates for the evaluated context. It does not authenticate by itself, change permissions or execute commands. v1 approvals remain readable and are not reinterpreted as authenticated.

See the [approval trust setup guide](docs/operations/approval-trust-setup.md) for the one-time host boundary requirements, [Sprint 008 readiness](docs/operations/readiness-sprint-008.md) for observed status and limits, and the [approval lifecycle design](docs/architecture/approval-lifecycle-design.md) for implementation boundaries. Local G2 observes permission only for the project root (`.`); another path does not satisfy the gate.

## Methodology

SpecForge combines:

1. **Spec-Driven Development:** explicit requirements, specifications and acceptance criteria.
2. **Sprint-based execution:** bounded tasks, dependencies, evidence and reviews.
3. **Architecture Decision Records (ADRs):** approved decisions retain identity and traceability.
4. **Readiness gates:** progressive checks before implementation or closure decisions.
5. **CACCP:** a protocol for recovering context across sessions, conversations and agents.
6. **Checkpoints and handoffs:** verifiable records of state, constraints, evidence and next action.
7. **Feature freeze:** scope control during review and closure.

Progress percentages do not replace evidence or independent acceptance. A recommendation is not an approval or permission.

## Token Efficiency & Cost-Aware AI Development

Token efficiency is a SpecForge design principle: keep useful context in versioned artifacts and retrieve only what the current activity needs. The aim is to avoid repeatedly reconstructing project context or passing complete conversations between agents; no percentage savings are promised.

```mermaid
flowchart LR
    U[Owner defines scope] --> P[Planning agent]
    P -->|specs, ADRs, constraints| G[(Git: canonical source)]
    G --> A[Architecture and review agent]
    A -->|decisions and review| G
    G --> I[Implementation agent]
    I -->|changes and evidence| G
    G --> R[Receiving agent retrieves selected context]
    R -->|next authorized task| U
```

| Traditional conversational handoff | SpecForge workflow |
|---|---|
| Copy long transcripts to explain the project again. | Retrieve checkpoint, handoff, decisions and references from Git. |
| Keep criteria and constraints scattered across messages. | Reuse canonical specifications, ADRs, scope and evidence. |
| Repeat research without checking what was already verified. | Check provenance, currency and recorded results before repeating work. |
| Each agent reconstructs state from its own conversation. | Each agent receives relevant context and verifies branch, HEAD, artifacts and blockers. |
| Strategic reasoning, execution and permissions can blur together. | Separate strategic reasoning, implementation and human approval. |

### Context reuse in practice

- **Planning** retrieves project purpose, requirements, decisions and constraints.
- **Implementation** retrieves the sprint, task, dependencies, criteria, relevant files and limits.
- **Review** retrieves changes, results, provenance and linked evidence without transferring the full implementation conversation.
- **Resuming another session** uses CACCP to verify repository identity, branch, HEAD, checkpoint, references and handoff. Missing or changed information remains visible for review.

Context Engineering, Context Persistence, Selective Context Retrieval, Context Reuse, Cross-Agent Context Continuity and Evidence-Driven Execution describe existing Core mechanisms and practices. Adapter architecture is agent-agnostic; Claude Code empirical validation remains deferred, and provider parity is not claimed.

Expected benefits include less repeated context reconstruction, less redundant transfer, better use of each agent's available quota and lower friction when switching agents. These are qualitative goals, not measured financial results. The approach is also described as **Cost-Aware AI Orchestration**, but planning and work allocation remain explicit and reviewable.

**Design concepts:** Token Efficiency · Context Engineering · Context Persistence · Selective Context Retrieval · Cross-Agent Context Continuity · Cost-Aware AI Orchestration · Agent-Agnostic Development · Context Reuse · Evidence-Driven Execution · Separation of Reasoning and Execution.

### Individual quotas versus total cost

Reducing redundant context may help avoid unnecessary use within one agent's quota. Splitting work across several agents, models or sessions can also increase total usage. Results depend on the task, provider and observed usage. SpecForge publishes no benchmarks or savings percentages, cannot measure tokens the host does not expose and does not guarantee financial savings.

AI Resource Governance can record limits, budgets and unknown values in reviewable plans. **SpecForge does not implement automatic model routing, automatic token optimization or billing.** Agent/model choice, task assignment and execution remain subject to explicit decisions and authorization.

## Practical case: MCP SQL Server

The reported workflow for the public [MCP SQL Server repository](https://github.com/SalvadorAndrade/mcp-sqlserver) illustrates the separation between reasoning and execution:

1. ChatGPT participates as architect and reviewer.
2. Codex implements authorized tasks.
3. SpecForge preserves decisions, checkpoints, handoffs and evidence in project artifacts.
4. GitHub stores those versioned artifacts.
5. ChatGPT retrieves state from the repository instead of receiving a complete transcript copied by the owner.

Project roles are configurable; this arrangement is an example, not a fixed assignment. The sequence is recorded as reported experience. During this preparation, restore and context-audit were also run locally against the complete public snapshot and both returned `READY`; that is not an independent test from a new ChatGPT conversation. Public evidence records a GitHub Actions SQL Server 2022 integration run, with four tools executed and 20 registered. It does not demonstrate individual execution of the other 16 tools, SQL Server Docker compatibility on macOS ARM64 or production readiness. The USD 0 budget is reported in that repository's records.

Claude and Claude Code, as well as other compatible agents, may fill configured roles when available and authorized. Claude Code empirical validation is deferred and is not presented as completed.

The [MCP SQL Server portfolio case](docs/showcase/mcp-sqlserver.md) collects sources, observed results and limitations. The [public-readiness review](docs/operations/public-readiness-audit.en.md) records the historical audit state and open findings after the distribution authorization.

## Validated project types and workflows

| Type or workflow | Demonstrated scope | Important limit |
|---|---|---|
| React + Vite + TypeScript | Generated profile, lockfile installation, typecheck, production build, local preview and initial browser check. | Bounded to the recorded fixture and versions in Sprint 007 evidence. |
| Python automation / CLI | Generated profile, local CLI and tests with synthetic data and no required service. | Does not establish initialization of another project's application. |
| SaaS starter with `PROJECT_ROOT` | A pinned `mickasmt/next-saas-stripe-starter` revision was imported; typecheck, build, local startup and public routes were checked. | Authentication, database, billing and payments were not verified; this is not a universal starter recommendation. |
| `ARCHIVE` strategy | Keeps a reviewed external source under `.specforge/upstream/` for bounded inspection. | Archiving does not integrate the app into the project root or certify that it works. A historical Saasy backend fixture had a build failure. |
| Agent-assisted initialization | Core includes adapters and skills; native discovery of a skill was observed in Codex. | Claude Code was unavailable for empirical testing; provider parity and native skill activation are not claimed. |

See [Sprint 007 delivery evidence](docs/operations/sprint-007-delivery-evidence.md), [R6 evidence](docs/operations/sprint-007-r6-h007-10-evidence.md) and [catalog research](docs/research/sprint-007-catalog-research.md) for source reviews and limitations.

## Main commands

The CLI is local. Inspection and planning commands do not write a project. `apply` is a separate local operation that requires a valid approval.

| Command | Purpose |
|---|---|
| `specforge --version` | Show the installed version. |
| `specforge discover --input BRIEF.json --json` | Validate Discovery and list missing information. |
| `specforge manifest validate --input MANIFEST.json --json` | Validate the canonical Project Manifest. |
| `specforge readiness evaluate --gate G0 --profile PROFILE.json --discovery BRIEF.json --json` | Evaluate a readiness gate. |
| `specforge approval digest --input APPROVAL-v2.json --json` | Calculate the material digest for a reusable scope without writing files. |
| `specforge approval verify --input .specforge/approvals/sprint.json --request REQUEST.json --trust-policy /protected/path/trust.json --json` | Verify signature, principal, delegation, scope, validity and revocation. Missing protected policy returns `NEEDS_REVIEW`. |
| `specforge permission inspect --input PERMISSION-REQUEST.json --json` | Inspect local or GitHub permissions read-only. |
| `specforge bootstrap catalog validate --json` | Validate local Bootstrap catalogs. |
| `specforge bootstrap plan --input PROFILE.json --json` | Create a read-only plan. |
| `specforge bootstrap apply --input PLAN.json --approval APPROVAL.json --json` | Apply an approved local plan. |
| `specforge spec validate --input RECORDS.json --json` | Validate requirements, specifications and acceptance criteria. |
| `specforge trace audit --input BUNDLE.json --json` | Audit traceability relationships and coverage. |
| `specforge sprint status --input BUNDLE.json --json` | Inspect derived sprint state. |
| `specforge sprint next --input BUNDLE.json --json` | Identify the next available task without executing it. |
| `specforge progress --input BUNDLE.json --json` | Calculate reported, verified and accepted progress. |
| `specforge skills list --json` | List the local skills registry. |
| `specforge agent doctor --agent codex --json` | Inspect observable capabilities without starting a session. |
| `specforge init --json` | Prepare an interactive profile and read-only Bootstrap plan. |
| `specforge checkpoint --input SEED.json --json` | Persist an explicit local checkpoint. |
| `specforge handoff create --input SEED.json --json` | Create a neutral handoff linked to a checkpoint. |
| `specforge context status --json` | Show branch, Git and current checkpoint state. |
| `specforge restore --json` | Recover the current context report without changing files. |
| `specforge context-audit --json` | Audit checkpoint, references, Git history and context state. |

See [Context Engine operations](docs/operations/context-engine.md), the [Bootstrap guide](docs/operations/bootstrap-guide.md), [installation guide](docs/installation.md) and [release notes](docs/releases/v0.1.0.md) for contracts and exact procedures. A checkpoint or handoff carries context; it grants no permission.

## Quick start

Requirements: Git and Python 3.12 or later. The repository is public. The v0.1.0 release and tag are historical artifacts that this change does not rebuild or modify.

```sh
git clone https://github.com/SalvadorAndrade/SpecForge.git
cd SpecForge
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m pip install --no-build-isolation --no-deps .
.venv/bin/specforge --version
.venv/bin/specforge context status --json
.venv/bin/specforge bootstrap catalog validate --json
```

Start with Discovery and review the profile before planning. Apply only after validating the plan and preparing approval for the specific project and destination. See the [Bootstrap guide](docs/operations/bootstrap-guide.md).

## Architecture

Core retains canonical contracts and shared rules; specialized engines reuse them. Agent adapters translate instructions and capabilities without replacing canonical logic.

```mermaid
flowchart LR
    A[SpecForge Core] --> B[Bootstrap Engine]
    A --> C[Context Engine]
    A --> D[Discovery and Readiness]
    A --> E[Starter Registry]
    A --> F[UI/UX Registry]
    A --> G[Feature Registry]
    A --> H[Skills and Agent Adapters]
```

The repository contains contracts, versioned catalogs, JSON schemas, templates and operating documentation. A catalog candidate does not become an implicit dependency, selection, approval or permission.

See the [architecture and operations diagrams](docs/showcase/diagrams.en.md) for the detailed flows.

## Context continuity and CACCP

[CACCP](context/protocols/continuity.md) is the canonical protocol for recovering and handing off context. It checks repository, branch, HEAD, checkpoint, reference hashes, working tree and handoff before work continues.

```mermaid
sequenceDiagram
    participant U as User
    participant A as Current agent
    participant R as Repository
    participant B as Another agent
    U->>A: Requests work
    A->>R: Reads checkpoint and handoff
    A->>R: Updates evidence and context
    B->>R: Recovers context
    B->>U: Continues the work
```

Git and versioned artifacts are the source of truth. Handoffs do not transfer private conversation memory or grant permission. See the [CACCP protocol](context/protocols/continuity.md) and [Context Engine](docs/operations/context-engine.md).

## Use cases

- Prepare a local automation that processes files without cloud dependencies.
- Evaluate a SaaS stack and components before accepting services or costs.
- Generate a React app and manage its dependencies separately from Bootstrap.
- Continue sprint work and recover decisions in another session.
- Prepare a reusable foundation for future projects such as Numera MX; Numera MX has not been initialized.

## Current status

SpecForge Core v0.1.0 is the first **pre-alpha and bounded** release; the repository is public under the later DC-045 authorization for original SpecForge code. Sprint 007 was closed administratively after PR #8, with its historical limitations documented. The Product Owner authorized Sprint 008 for Approval Lifecycle & Gate Resolution; it is active on its implementation branch and its criteria await independent architectural review. Global implementation readiness remains blocked and global progress is `UNKNOWN` without an approved baseline. G4 and G5 are not implemented. See the [release notes](docs/releases/v0.1.0.md) and [Sprint 008 evidence](docs/operations/sprint-008-implementation-evidence.md). Numera MX has not been initialized and requires separate authorization.

## Created by

**Salvador Martínez Andrade**

SpecForge was created to avoid repeating project setup, preserve continuity across sessions and agents, improve governance and traceability, and provide a reusable foundation for real products.

## Repository and license

This GitHub repository is **public**. Original SpecForge code is distributed under MIT under DC-045 and the [LICENSE](LICENSE) file. That license does not extend to third-party source, dependencies, starters, documentation, skills or visual assets; their licenses and notices remain applicable. The historical audit retains open findings and limitations in the [public-readiness report](docs/operations/public-readiness-audit.en.md).
