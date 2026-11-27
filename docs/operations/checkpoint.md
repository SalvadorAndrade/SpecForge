# Checkpoint — S004 context persisted

This file is generated from the structured checkpoint; JSON is authoritative.

## Identity and Git

- Checkpoint: `chk-6fcadbc8a465` (schema 1.0).
- Created (UTC): `2026-11-27T20:30:51Z`.
- Project: `specforge`; repository: `https://github.com/SalvadorAndrade/SpecForge.git`.
- Branch: `feature/sprint-004-advisors-cost-governance`; context commit: `b3e675ed6037bb30d67bb3f49ba66879b6fff6f6`.
- Working tree at capture: `clean`.
- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.
- Persistence: `local`; local revision `1`.

## Session and goal

- Session: `codex-sprint-004-remediation-r1-2026-11-27`; role: `implementer`.
- Sprint/task: `S004` / `unspecified`.
- Objective: Entregar las correcciones R1 de H004-01, H004-02, H004-03 y H004-05 para revisión arquitectónica independiente, sin cerrar el sprint.

## Authorized scope and references

- Corregir semántica de atributos críticos de asesores
- Propagar incertidumbre de almacenamiento a totales CI/CD
- Validar semánticamente la proyección CI/CD contra Discovery y Manifest canónicos
- Completar evaluación integral del presupuesto AI por escenarios y moneda
- Actualizar evidencia y pruebas del PR #5 existente
- Publicar solo feature/sprint-004-advisors-cost-governance y mantener el PR #5 Draft
- Decisions: DC-001, DC-002, DC-003, DC-004, DC-005, DC-006, DC-007, DC-008, DC-009, DC-010, DC-011, DC-012, DC-013, DC-014, DC-015, DC-016, DC-017, DC-018, DC-019, DC-020, DC-021.
- Acceptance: AC-004.

## Evidence

- [passed/test] Unittest completo: 159 aprobadas, 0 fallidas, 0 omitidas; conserva 144 pruebas y agrega 15 regresiones R1 (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/command] Compileall, esquemas Draft 2020-12 y catálogo canónico de 23 candidatos/96 evidencias validados (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/test] 205 enlaces relativos, git diff --check y escaneo de secretos/rutas personales sin errores (`docs/operations/sprint-004-delivery-evidence.md`)
- [informational/review] Product Owner reporta que la segunda revisión acepta H004-04, H004-06 y H004-07 para el alcance de Core; H004 R1 espera revisión independiente (`docs/operations/sprint-004-delivery-evidence.md`)

## Changes and unpersisted information

- `docs/architecture/advisors-and-cost-governance.md` — Semántica de atributos, proyección CI/CD, almacenamiento y presupuesto AI documentados
- `docs/operations/sprint-004-delivery-evidence.md` — Matriz CA/H actualizada con 159 pruebas y límites de aceptación
- `src/specforge/advisors.py` — Correspondencia, suficiencia, vigencia y contradicción de evidencia crítica
- `src/specforge/catalogs/advisor-candidates.v1.json` — Evidencia canónica de licencia enlazada a dimensión, sujeto y alcance
- `src/specforge/governance.py` — Propagación storage, proyección semántica y presupuesto AI por escenario/moneda
- `src/specforge/schemas/advisor-candidate-catalog.schema.json` — Vínculos de dimensión/sujeto/alcance permitidos en evidencia canónica
- `src/specforge/schemas/advisor-evaluation.schema.json` — Dimensión general declarativa para evidencia no crítica
- `tests/fixtures/sprint-004/fixture-a-stack.json` — Valores de evidencia sintética tipados y con dimensión general explícita
- `tests/fixtures/sprint-004/fixture-b-stack.json` — Valores de evidencia sintética tipados y con dimensión general explícita
- `tests/fixtures/sprint-004/fixture-c-stack.json` — Valores de evidencia sintética tipados y con dimensión general explícita
- `tests/test_sprint004_advisors.py` — 15 regresiones R1 para los cuatro hallazgos

## Blockers and pending work

- No active implementation blockers recorded.
- Revisar H004-01-R1, H004-02-R1, H004-03-R1, H004-05-R1 y CA-004 afectados en el Draft PR #5 (owner: Architect / Independent Reviewer; phase: Revisión final independiente de Sprint 004)
- Instalación completa del wheel en un entorno nuevo permanece pendiente; no se repitió ni instaló ninguna dependencia (owner: Implementer; phase: Sprint 007)

## Constraints

- Mantener DC-001..DC-021 y CACCP-001..CACCP-012
- No modificar main; no hacer merge; no cerrar Sprint 004; no iniciar Sprint 005
- Mantener readiness global implementation: blocked
- Mantener el PR #5 en Draft
- No añadir dependencias, servicios, infraestructura, workflows, MCP ni costos
- Presupuesto adicional USD 0
- No autocertificar aceptación arquitectónica

## Next action

El arquitecto independiente debe recuperar el contexto desde la rama autorizada del PR #5 y revisar H004-01-R1, H004-02-R1, H004-03-R1, H004-05-R1 y los criterios CA-004 afectados.

## Integrity and recovery

- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.
- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.
- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.
