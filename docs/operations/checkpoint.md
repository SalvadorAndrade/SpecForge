# Checkpoint — S004 context persisted

This file is generated from the structured checkpoint; JSON is authoritative.

## Identity and Git

- Checkpoint: `chk-ec5ebfd9fb8b` (schema 1.0).
- Created (UTC): `2026-11-27T20:59:34Z`.
- Project: `specforge`; repository: `https://github.com/SalvadorAndrade/SpecForge.git`.
- Branch: `feature/sprint-004-advisors-cost-governance`; context commit: `e2a71638790b562e439e48b8f2d5e5a3ac3a3272`.
- Working tree at capture: `clean`.
- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.
- Persistence: `local`; local revision `1`.

## Session and goal

- Session: `codex-sprint-004-authorized-closure-premerge-2026-11-27`; role: `implementer`.
- Sprint/task: `S004` / `unspecified`.
- Objective: Registrar aceptación arquitectónica previa al merge y preparar el cierre autorizado condicional de Sprint 004.

## Authorized scope and references

- Registrar el dictamen pre-merge de 95% y diferenciarlo del cierre final
- Repetir validaciones finales y documentar continuidad sintética corregida
- Realizar squash merge del PR #5 solo si pasan todas las condiciones autorizadas
- Actualizar documentos canónicos después del merge y verificar continuidad desde main
- Mantener Sprint 005 no planificado y no iniciado
- Decisions: DC-001, DC-002, DC-003, DC-004, DC-005, DC-006, DC-007, DC-008, DC-009, DC-010, DC-011, DC-012, DC-013, DC-014, DC-015, DC-016, DC-017, DC-018, DC-019, DC-020, DC-021.
- Acceptance: AC-004.

## Evidence

- [passed/test] Unittest completo ejecutado por implementador en HEAD auditado 34feb74269bc5cadd8c27cf8f255bb706f76afe4: 159 aprobadas, 0 fallidas, 0 omitidas (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/command] Compileall; 13 esquemas Draft 2020-12; 10 fixtures positivos; CLI y verificación de siete hashes de referencias (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/test] Repositorio temporal: feature commit antes de checkpoint/handoff, squash pierde ascendencia, checkpoint viejo STALE/COMMIT_NOT_ANCESTOR, artefactos intactos y nuevo contexto READY/READY/VALID (`docs/operations/sprint-004-delivery-evidence.md`)
- [passed/command] 205 enlaces Markdown relativos verificados; git diff --check aprobado; escaneo de 65 rutas cambiadas sin coincidencias sensibles (`docs/operations/sprint-004-delivery-evidence.md`)
- [informational/review] Dictamen comunicado por PO: arquitectura estática de solo lectura acepta H004-01..07 y CA-004-01..09, 95%; arquitecto no repitió 159 pruebas ni recalculó checkpoint R1 (`docs/operations/sprint-004-delivery-evidence.md`)
- [informational/review] Autorización explícita del PO para squash merge condicionado a todas las validaciones finales; sin autorización de planificar Sprint 005 (`docs/operations/sprint-004-delivery-evidence.md`)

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
- Revalidar branch/PR HEAD, Draft/mergeable/permisos, pasar validaciones finales, publicar checkpoint de premerge, convertir PR a Ready y hacer squash solo si las condiciones siguen satisfechas. (owner: Implementer; phase: Cierre autorizado Sprint 004)
- Tras merge, sincronizar main fast-forward, actualizar canónicos, generar checkpoint/handoff definitivos y verificar hashes/restore/audit/handoff/árbol limpio. (owner: Implementer; phase: Cierre autorizado Sprint 004)
- La instalación completa del wheel en un entorno nuevo permanece diferida; no instalar dependencias ahora. (owner: Implementer; phase: Sprint 007)

## Constraints

- Conservar DC-001..DC-021 y CACCP-001..CACCP-012
- No cambiar funcionalidad después del HEAD auditado; commits adicionales solo documentales y de continuidad
- No realizar merge si alguna validación final falla; no revertir automáticamente
- Mantener framework.yaml readiness implementation: blocked
- No planificar ni iniciar Sprint 005
- Presupuesto adicional USD 0; no añadir dependencias, servicios, infraestructura, workflows o MCP

## Next action

Completar las verificaciones de PR y contexto después de publicar este registro; si siguen pasando, convertir PR #5 a Ready, squash merge autorizado, sincronizar main y documentar/verificar cierre en main.

## Integrity and recovery

- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.
- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.
- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.
