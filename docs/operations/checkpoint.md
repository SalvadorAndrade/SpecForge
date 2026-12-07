# Checkpoint — S008 context persisted

This file is generated from the structured checkpoint; JSON is authoritative.

## Identity and Git

- Checkpoint: `chk-671cb66ee4f9` (schema 1.0).
- Created (UTC): `2026-12-07T03:41:17Z`.
- Project: `specforge`; repository: `https://github.com/SalvadorAndrade/SpecForge.git`.
- Branch: `feature/sprint-008-approval-lifecycle`; context commit: `ad90b8393c79c5d06e4fd253fa8270230740c582`.
- Working tree at capture: `clean`.
- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.
- Persistence: `local`; local revision `1`.

## Session and goal

- Session: `codex-s008-final-governance-reconciliation`; role: `implementer`.
- Sprint/task: `S008` / `unspecified`.
- Objective: Adoptar normativamente las modalidades CACCP híbridas ya aceptadas y dejar explícito el cambio de assurance declarativo pendiente de aprobación.

## Authorized scope and references

- Actualizar CACCP y documentación de adapters para Bootstrap Transfer, Remote Recovery y Fallback Transfer sobre los contratos existentes.
- Registrar la disposición arquitectónica comunicada, preservar Sprint 008 y las propuestas S009/FEAT-001 como backlog.
- Documentar una propuesta mínima de assurance y el flujo MCP Redis sin ejecutarlo.
- Decisions: (none recorded).
- Acceptance: (none recorded).

## Evidence

- [passed/command] git pull --ff-only completado sin cambios; rama feature y PR #10 Draft confirmados. (`docs/operations/sprint-008-governance-reconciliation.md`)
- [passed/artifact] Checkpoint previo y sus 14 referencias coincidieron; handoff previo VALID con allowed_operations vacío y permission_grant=false. (`docs/operations/sprint-008-governance-reconciliation.md`)
- [informational/command] Restore y context-audit ejecutados y permanecen BLOCKED por los bloqueos de gobernanza ya registrados; handoff show permanece VALID. (`docs/operations/sprint-008-governance-reconciliation.md`)
- [passed/command] git diff --check y 41 enlaces locales en 12 documentos pasaron; no se ejecutó suite de pruebas ni se cambió código/schema. (`docs/operations/sprint-008-governance-reconciliation.md`)

## Changes and unpersisted information

- `context/protocols/continuity.md` — Define las tres modalidades CACCP y su separación de permisos.
- `AGENTS.md` — Instruye Bootstrap inicial y Remote/Fallback Recovery conforme a CACCP.
- `CLAUDE.md` — Remite a las modalidades canónicas para la superficie Claude.
- `docs/architecture/proposals/approval-assurance-policy-change.md` — Propone modificación explícita de CF-006/CF-011 y G1/G2; pendiente de aprobación.
- `docs/operations/sprint-008-governance-reconciliation.md` — Registra alcance, evidencia, limitaciones y siguiente paso.

## Blockers and pending work

- ASSURANCE_DECLARATIVE_CHANGE_PENDING — El uso declarativo para operaciones locales requeriría cambio a reglas canónicas y un contrato de assurance; no se implementó. (owner: Product Owner / arquitecto independiente; recovery: Aprobar, rechazar o acotar la propuesta explícita y solicitar revisión arquitectónica antes de modificar CF-006/CF-011, G1/G2 o schemas.)
- CONTEXT_AUDIT_PREEXISTING_BLOCKERS — Restore y context-audit siguen BLOCKED por restricciones previas del proyecto; la integridad del checkpoint/handoff seleccionado sí se verificó. (owner: Product Owner / arquitecto independiente; recovery: Resolver cada bloqueo en su autorización correspondiente; no suprimirlos en esta reconciliación.)
- MCP_REDIS_NOT_REEVALUATED — El flujo de migración quedó preparado, pero no se inspeccionó ni evaluó MCP Redis en esta tarea. (owner: Product Owner / ejecutor autorizado; recovery: Ejecutar una evaluación separada, read-only y autorizada cuando el propietario la habilite.)
- S009_FEAT001_BACKLOG_ONLY — DEF-001/DEF-002 son candidatos S009 y FEAT-001 es una iniciativa futura; no hay autorización para iniciarlos. (owner: Product Owner; recovery: Mantenerlos en backlog hasta decisión y autorización separadas.)
- Decidir expresamente si autoriza la propuesta de aprobaciones declarativas para el subconjunto rutinario local y el cambio mínimo descrito. (owner: Product Owner; phase: antes de cambiar assurance o contratos)
- Verificar adopción CACCP híbrida, adapters y que G1/G2/CF-006/CF-011 permanecen sin cambio. (owner: arquitecto independiente; phase: revisión de esta entrega)
- Reevaluar MCP Redis solo bajo autorización propia; no usar esta entrega como permiso. (owner: Product Owner / ejecutor autorizado; phase: fase posterior separada)

## Constraints

- Presupuesto adicional USD 0.
- Sprint 008 conserva su alcance, criterios y pesos; permanece activo.
- No modificar PipelineForge ni MCP Redis; no alterar históricos, tags o releases.
- No iniciar S009 ni S010, ni implementar FEAT-001.
- No cambiar CF-006/CF-011, ADR 0004, G1/G2 o schemas para permitir declaraciones sin aprobación explícita.
- No merge, release, publicación adicional, operación externa ni grant de permisos.

## Next action

Someter la reconciliación documental y la propuesta de assurance al Product Owner/arquitecto; mantener PR #10 Draft y esperar aprobación explícita antes de cualquier cambio a reglas o contratos.

## Integrity and recovery

- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.
- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.
- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.
