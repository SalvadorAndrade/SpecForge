# Checkpoint — S004 context persisted

This file is generated from the structured checkpoint; JSON is authoritative.

## Identity and Git

- Checkpoint: `chk-eb25d25bead2` (schema 1.0).
- Created (UTC): `2026-11-27T21:04:39Z`.
- Project: `specforge`; repository: `https://github.com/SalvadorAndrade/SpecForge.git`.
- Branch: `main`; context commit: `47de961f034197e91595b2b67491979d80b3185a`.
- Working tree at capture: `clean`.
- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.
- Persistence: `local`; local revision `1`.

## Session and goal

- Session: `codex-sprint-004-postmerge-recovery-check-2026-11-27`; role: `implementer`.
- Sprint/task: `S004` / `unspecified`.
- Objective: Verificar continuidad recuperable desde main tras el squash autorizado, antes de registrar cierre formal y aceptación final.

## Authorized scope and references

- Verificar recuperación de contexto en main después del squash de PR #5
- Conservar intactos checkpoints y handoffs históricos
- Después de que restore/audit/handoff pasen, actualizar canónicos con cierre Sprint 004 y aceptación 100%
- Generar y verificar artefactos definitivos tras consolidar los canónicos
- Mantener Sprint 005 no planificado y no iniciado
- Decisions: DC-001, DC-002, DC-003, DC-004, DC-005, DC-006, DC-007, DC-008, DC-009, DC-010, DC-011, DC-012, DC-013, DC-014, DC-015, DC-016, DC-017, DC-018, DC-019, DC-020, DC-021.
- Acceptance: AC-004.

## Evidence

- [informational/review] PO reporta dictamen arquitectónico estático: H004-01..07 y CA-004-01..09 aceptados, 95% premerge; CA-004-10 condicionado. (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/test] Premerge ejecutado por implementador: unittest 159/159; compileall, 13 esquemas, 10 fixtures positivos, CLI y síntesis de squash aprobados. (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/command] En main, el checkpoint premerge cae en STALE/COMMIT_NOT_ANCESTOR tras squash; el digest del artefacto permanece válido. (`docs/operations/sprint-004-delivery-evidence.md`)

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
- `docs/operations/sprint-004-delivery-evidence.md` — Dictamen pre-merge 95%, autorización condicionada, límites de revisión estática y resultado de continuidad sintética registrados

## Blockers and pending work

- No active implementation blockers recorded.
- Generar/persistir checkpoint y handoff de recuperación en main; verificar restore READY, audit READY, handoff VALID y hashes. (owner: Implementer; phase: Cierre Sprint 004)
- Tras pasar la recuperación de main, actualizar README/framework/roadmap/plan/module-contracts/traceability/evidence con cierre y 100% final. (owner: Implementer; phase: Cierre Sprint 004)
- Tras consolidar canónicos, generar los artefactos definitivos y publicar reporte final de continuidad en PR #5. (owner: Implementer; phase: Cierre Sprint 004)
- Instalación limpia del wheel en un entorno nuevo continúa diferida. (owner: Implementer; phase: Sprint 007)

## Constraints

- Conservar DC-001..DC-021 y CACCP-001..CACCP-012
- Mantener readiness global implementation: blocked
- Presupuesto adicional USD 0; no añadir dependencias, servicios, infraestructura, workflows o MCP
- No modificar funcionalidad ni artefactos históricos
- No planificar ni iniciar Sprint 005

## Next action

Persistir el checkpoint/handoff de recuperación en main y verificar restore/audit/handoff antes de registrar CA-004-10 y el cierre documental.

## Integrity and recovery

- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.
- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.
- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.
