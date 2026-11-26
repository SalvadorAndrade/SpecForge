# Sprint 000 — Research & Benchmarking (cerrado)
Goal: smallest reusable core capable of initializing Numera MX; avoid building the entire framework before pilot. Codex implements after approval; ChatGPT architecture and review.

## Research tasks
- S000-01 Benchmark existing frameworks and reuse opportunities.
- S000-02 Verify Codex and Claude Code commands, skills, hooks, permissions, status and adapter compatibility.
- S000-03 Audit Spec Kit, Impeccable, Claude Mem, Goal Spec and Agent Skills: source, license, version, maintenance, security, cost.
- S000-04 Evaluate Git checkpoint/restore, cross-chat retrieval and optional remote context.
- S000-05 Evaluate bounded sprint loops and deterministic readiness/progress.
- S000-06 Design proportional CI and cost governance; verify GitHub billing and permissions.
- S000-07 Evaluate MCP catalog, least privilege and activation.
- S000-08 Evaluate local deployment, Open SaaS and alternative starters; no installation.
- S000-09 Propose minimal architecture and accelerated pilot roadmap, with acceptance criteria and deferred scope.
- S000-10 Record risks, unresolved decisions, evidence and checkpoint for owner review.

Acceptance: dated primary sources, compatibility and license evidence, alternatives and costs, explicit unresolved questions, owner approval before implementation. Record findings in docs/research/ and update checkpoint. Report completed tasks out of 10, not implementation percentage. No paid CI, infrastructure, external installs, application code or production changes. Do not push or merge without owner approval. Numera MX uses synthetic datasets for portfolio validation, not verified active subscriber lists.

## Estado de revisión

Evidencia y remediación: [índice](../../research/README.md), [hallazgos](../../research/architecture-remediation.md). Decisiones aprobadas: [registro DC](../../architecture/adr/0001-approved-baseline.md). La segunda revisión técnica aprobó el commit b295a2919a5685f9881f759388a7cb68d3dc325f. DC-001..DC-010 aprobadas. H-001..H-007 aceptados o diferidos; H-008 resuelto en el checkpoint. PO autorizó cierre y merge el 2026-11-25. GitHub confirmó squash merge del [PR #1](https://github.com/SalvadorAndrade/SpecForge/pull/1): 4ab0a7fc454411e52ba596caba79fe2fe5c6e12a. Sprint cerrado con 10/10 tareas documentadas; las validaciones funcionales diferidas no se consideran ejecutadas. Compatibilidad empírica se valida en 006. Estado vigente y restricciones: [checkpoint](../../operations/checkpoint.md).
