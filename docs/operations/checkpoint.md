# Checkpoint — S004 context persisted

This file is generated from the structured checkpoint; JSON is authoritative.

## Identity and Git

- Checkpoint: `chk-0e7bdd7fdc2e` (schema 1.0).
- Created (UTC): `2026-11-27T19:33:45Z`.
- Project: `specforge`; repository: `https://github.com/SalvadorAndrade/SpecForge.git`.
- Branch: `feature/sprint-004-advisors-cost-governance`; context commit: `45ce627b216d5e2728f30e0006dada3faa56ada6`.
- Working tree at capture: `clean`.
- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.
- Persistence: `local`; local revision `1`.

## Session and goal

- Session: `codex-sprint-004-remediation-2026-11-27`; role: `implementer`.
- Sprint/task: `S004` / `unspecified`.
- Objective: Resolver H004-01..H004-07 y entregar evidencia revisable de Sprint 004 en el PR #5 sin cerrar el sprint.

## Authorized scope and references

- Corregir H004-01..H004-07
- Actualizar contratos, pruebas y evidencia de Sprint 004
- Publicar únicamente feature/sprint-004-advisors-cost-governance
- Mantener el PR #5 en Draft para revisión independiente
- Decisions: DC-001, DC-002, DC-003, DC-004, DC-005, DC-006, DC-007, DC-008, DC-009, DC-010, DC-011, DC-012, DC-013, DC-014, DC-015, DC-016, DC-017, DC-018, DC-019, DC-020, DC-021.
- Acceptance: AC-004.

## Evidence

- [passed/test] Unittest completo: 144 aprobadas, 0 fallidas, 0 omitidas; conserva las 112 previas (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/command] compileall, 13 esquemas Draft 2020-12 y 8 fixtures positivos validados (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/test] Siete comandos CLI de Sprint 004 ejecutados con salidas JSON esperadas (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/test] Wheel construido con setuptools existente; 35 recursos idénticos y CLI ejecutado fuera del checkout (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/command] 205 enlaces relativos en 79 documentos Markdown resuelven; escaneo de cambios sin secretos ni rutas personales; git diff --check aprobado (`docs/operations/sprint-004-delivery-evidence.md`)
- [pending/review] PR #5 abierto y Draft sobre la rama autorizada; aceptación arquitectónica independiente pendiente

## Changes and unpersisted information

- `docs/architecture/advisors-and-cost-governance.md` — Cambio incluido en el commit de remediación H004-01..H004-07
- `docs/operations/sprint-004-delivery-evidence.md` — Cambio incluido en el commit de remediación H004-01..H004-07
- `src/specforge/advisors.py` — Cambio incluido en el commit de remediación H004-01..H004-07
- `src/specforge/catalogs/advisor-candidates.v1.json` — Cambio incluido en el commit de remediación H004-01..H004-07
- `src/specforge/cli.py` — Cambio incluido en el commit de remediación H004-01..H004-07
- `src/specforge/governance.py` — Cambio incluido en el commit de remediación H004-01..H004-07
- `src/specforge/schemas/advisor-evaluation.schema.json` — Cambio incluido en el commit de remediación H004-01..H004-07
- `src/specforge/schemas/ai-resource-plan.schema.json` — Cambio incluido en el commit de remediación H004-01..H004-07
- `src/specforge/schemas/cicd-plan.schema.json` — Cambio incluido en el commit de remediación H004-01..H004-07
- `starters/catalog/open-saas.yaml` — Cambio incluido en el commit de remediación H004-01..H004-07
- `tests/fixtures/sprint-004/ai-bounded-plan.json` — Cambio incluido en el commit de remediación H004-01..H004-07
- `tests/fixtures/sprint-004/cicd-shared-quota.json` — Cambio incluido en el commit de remediación H004-01..H004-07
- `tests/fixtures/sprint-004/deployment-not-applicable.json` — Cambio incluido en el commit de remediación H004-01..H004-07
- `tests/fixtures/sprint-004/fixture-a-stack.json` — Cambio incluido en el commit de remediación H004-01..H004-07
- `tests/fixtures/sprint-004/fixture-b-stack.json` — Cambio incluido en el commit de remediación H004-01..H004-07
- `tests/fixtures/sprint-004/fixture-c-stack.json` — Cambio incluido en el commit de remediación H004-01..H004-07
- `tests/test_sprint004_advisors.py` — Cambio incluido en el commit de remediación H004-01..H004-07

## Blockers and pending work

- SPRINT-004-INDEPENDENT-ACCEPTANCE — Aceptación arquitectónica independiente de H004-01..H004-07 y CA-004-01..CA-004-10 pendiente. (owner: Architect / Independent Reviewer; recovery: Recuperar el contexto CACCP desde la rama y revisar el PR #5 en Draft.)
- Revisión arquitectónica independiente de remediaciones y criterios CA-004 (owner: Architect / Independent Reviewer; phase: Aceptación de Sprint 004)
- Instalación limpia en un entorno nuevo no ejecutada; wheel e importación fuera del checkout sí verificados (owner: Implementer; phase: Validación de empaquetado cuando exista entorno autorizado sin instalar dependencias adicionales)

## Constraints

- No merge ni cierre de Sprint 004
- No iniciar Sprint 005
- Mantener framework.yaml implementation: blocked
- Presupuesto adicional USD 0
- No nuevos workflows, infraestructura, servicios ni dependencias
- No modificar decisiones DC-001..DC-021

## Next action

El arquitecto debe recuperar el checkpoint desde la rama autorizada, verificar el HEAD del PR #5 y revisar independientemente H004-01..H004-07 y CA-004-01..CA-004-10.

## Integrity and recovery

- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.
- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.
- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.
