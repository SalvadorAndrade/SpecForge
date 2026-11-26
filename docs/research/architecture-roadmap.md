# Minimal architecture and accelerated Numera MX roadmap
Proposal only: pending ChatGPT architecture review and Product Owner approval. No proposed modules are implemented.

## Minimum reusable core

1. Versioned project manifest: name/slug, objective, scope, maturity, chosen stack/deployment, configurable roles, budget, sources of truth and SpecForge version.
2. Git-backed docs: vision, requirements/spec, ADR, sprint, acceptance, evidence, checkpoint. Stable IDs and explicit links.
3. Small local readiness/progress verifier: validate schema, required fields, references, statuses and evidence; output READY/BLOCKED/NEEDS_REVIEW plus reasons. No AI or remote service as source of deterministic truth.
4. Agent Skills as reusable neutral workflow content; brief AGENTS.md and CLAUDE.md adapters explain local invocation/limits and point to canonical docs.
5. Standard checkpoint/handoff with branch+commit, state, decisions, evidence, validation, risks and next task.
6. Bootstrap/update only after proving initialization; versioned, non-destructive, explicit upgrades.

Defer dashboard, remote DB/embeddings, autonomous memory, required MCP, multiagent orchestration, mandatory hooks, autonomous loops, generated CI and hosted deployment.

## SpecForge acceptance proposal

- Initialize an isolated sample project with manifest and Git-backed docs.
- Configure name, objective, roles, stack and deployment without hardcoded Numera-specific behavior.
- Verifier blocks missing required fields/gates and gives repeatable reasons.
- Progress derives from tasks and accepted evidence at a commit, not unsupported prose.
- A new session/agent with authorized repo access restores from checkpoint.
- Codex and Claude adapters point to common canonical docs; unsupported features remain explicit.
- Upgrades never overwrite customization silently.
- Fixtures are synthetic and marked as fictional.
- No mandatory remote service or recurring cost.

## Accelerated pilot path

1. Clarify Numera MX user/problem and meaning of the product; existing sources do not define these details.
2. Agree one representative numbering/correlation scenario and explicit exclusions.
3. Generate entirely synthetic records; define minimum data model, privacy/security risks and retention.
4. Compare local app vs SaaS and stack choices from requirements. Wasp Open SaaS is a candidate only if its stack/features fit.
5. Specify normal, duplicate/concurrent, boundary and failure cases with testable acceptance.
6. Pass scope/data/stack/deployment readiness; assign open risks and owners.
7. Build one local vertical slice after approval; proportional unit/integration tests; no real customers, authority integrations, payment or production.
8. Verify acceptance, evidence, drift and reproducibility; checkpoint.
9. Exit with reproducible demo, synthetic fixture generator, setup docs without secrets, visible deferred scope and PO acceptance.

## Suggested SpecForge sequence for approval

S001 architecture/schema and license/runtime decisions; S002 Git-first context/checkpoint; S003 discovery/readiness verifier; S004 stack/starter/deployment/cost; S005 specs/tasks/evidence/progress; S006 minimum Codex/Claude adapters; S007 optional skills/MCP registry security; S008 manual sprint workflow. Consider CI, services and loops only after pilot evidence and approval. This proposal does not replace roadmap.md automatically.

Data graph: ProjectManifest → Requirements/Specs → SprintPlan → Tasks → AcceptanceEvidence → Checkpoint. ADRs record rationale, status, owner and source. Verifier output is reproducible from versioned inputs; indexes remain derived.
