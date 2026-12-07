# Checkpoint — S008 context persisted

This file is generated from the structured checkpoint; JSON is authoritative.

## Identity and Git

- Checkpoint: `chk-bc6f4f0f0f39` (schema 1.0).
- Created (UTC): `2026-12-07T03:06:07Z`.
- Project: `specforge`; repository: `https://github.com/SalvadorAndrade/SpecForge.git`.
- Branch: `feature/sprint-008-approval-lifecycle`; context commit: `0b7e2cfcd127c02ebbf1c5f76c52abc9f3cff1cf`.
- Working tree at capture: `clean`.
- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.
- Persistence: `local`; local revision `1`.

## Session and goal

- Session: `codex-caccp-hybrid-proposal-20261206`; role: `implementer`.
- Sprint/task: `S008` / `unspecified`.
- Objective: Preparar una propuesta arquitectónica mínima de continuidad híbrida CACCP, separada de autorizaciones de ejecución.

## Authorized scope and references

- Evaluar Bootstrap Transfer, Remote Recovery y Fallback Transfer reutilizando checkpoint/handoff existentes.
- Evaluar una política proporcional de autenticidad sin cambiar controles obligatorios.
- Aplicar el flujo documentalmente al caso MCP Redis sin inspeccionar ni modificar su repositorio.
- Persistir la propuesta y su estado en el PR #10 con checkpoint y handoff.
- No iniciar otro sprint ni modificar código funcional o políticas obligatorias.
- Decisions: (none recorded).
- Acceptance: (none recorded).

## Evidence

- [informational/artifact] Propuesta documental no aprobada con selección de tres modalidades, límites de confianza, aplicación al caso MCP Redis y cambios mínimos sugeridos. (`docs/architecture/caccp-hybrid-continuity-proposal.md`)
- [passed/command] Validación documental limitada: git diff --check limpio y dos enlaces Markdown locales sin roturas; no se ejecutaron pruebas ni evaluaciones de readiness. (`docs/architecture/caccp-hybrid-continuity-proposal.md`)
- [informational/artifact] Se preserva R1: observaciones GitHub PRE_EXECUTION no prueban permiso exacto, handoff no concede operaciones y la revisión independiente sigue pendiente. (`docs/operations/sprint-008-architectural-corrections-r1.md`)
- [informational/artifact] El caso MCP Redis se usa como escenario documental; sus gates se conservan reportados y no se inspeccionó ni modificó el repositorio del caso. (`docs/operations/sprint-008-mcp-redis-evaluation.md`)

## Changes and unpersisted information

- `docs/architecture/caccp-hybrid-continuity-proposal.md` — Nueva propuesta no normativa para Bootstrap Transfer, Remote Recovery y Fallback Transfer, con límites de aprobación y caso MCP Redis.

## Blockers and pending work

- HYBRID_CONTINUITY_PROPOSAL_REVIEW_PENDING — La propuesta no está aprobada; los documentos normativos y el código permanecen sin cambios. (owner: arquitecto independiente / Product Owner; recovery: Revisar la propuesta y aprobar expresamente cualquier cambio posterior a CACCP, ADR, contratos o adapters.)
- INDEPENDENT_REVIEW_PENDING — La aceptación independiente de R1 y de la propuesta híbrida sigue pendiente. (owner: arquitecto independiente; recovery: Revisar las correcciones R1 de Sprint 008 y esta propuesta documental.)
- GITHUB_EXACT_PERMISSION_UNPROVEN — Permiso exacto de operación GitHub sigue NEEDS_REVIEW bajo la evidencia previa actual. (owner: operador autorizado / GitHub; recovery: No convertir preflight a PASS; registrar solo resultado de una operación explícita autorizada cuando sea verificable.)
- PUBLIC_HISTORY_FINDINGS_OPEN — Los hallazgos de privacidad/historial permanecen abiertos. (owner: Product Owner / arquitecto independiente; recovery: Resolver o aceptar los hallazgos históricos por decisión separada.)
- TRUST_BOUNDARY_NOT_CONFIGURED — La frontera de confianza real no está configurada. (owner: administrador del host / Product Owner; recovery: Configurar trust store protegido antes de operaciones que requieran autenticidad verificable.)
- MCP_REDIS_EMPIRICAL_PENDING — MCP Redis permanece sin evaluación real nueva; no se modificó. (owner: Product Owner / ejecutor autorizado; recovery: Toda inspección adicional o acción sobre MCP Redis requiere autorización específica del proyecto.)
- Evaluar si las tres modalidades pueden incorporarse sin duplicar el Context Engine y si la propuesta preserva CACCP-009. (owner: arquitecto independiente; phase: revisión arquitectónica)
- Aprobar por separado cualquier enmienda a CACCP/ADR/contratos o política proporcional de assurance. (owner: Product Owner / arquitecto independiente; phase: antes de cualquier cambio normativo o funcional)
- MCP Redis requiere autorización propia para cualquier recuperación desde su checkout o acción externa. (owner: Product Owner / ejecutor autorizado; phase: actividad independiente)

## Constraints

- Presupuesto adicional USD 0.
- No cambiar código funcional, CACCP normativo, Constitución, ADR, contratos, adapters ni gates en esta entrega.
- No iniciar otro sprint; no modificar ni ejecutar operaciones en MCP Redis.
- No interpretar transferencias, hashes, firmas o readiness como permiso efectivo.
- No hacer merge ni publicar v0.1.1; el handoff no concede permisos.

## Next action

Solicitar revisión arquitectónica independiente de la propuesta; esperar aprobación explícita antes de modificar CACCP, ADR, contratos o lógica de autenticidad.

## Integrity and recovery

- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.
- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.
- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.
