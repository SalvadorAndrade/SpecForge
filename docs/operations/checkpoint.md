# Checkpoint — S008 context persisted

This file is generated from the structured checkpoint; JSON is authoritative.

## Identity and Git

- Checkpoint: `chk-ab44c9a33ffa` (schema 1.0).
- Created (UTC): `2026-12-06T02:58:16Z`.
- Project: `specforge`; repository: `https://github.com/SalvadorAndrade/SpecForge.git`.
- Branch: `feature/sprint-008-approval-lifecycle`; context commit: `95fe718a54ec0cf4ae9385056c6a2f7eae673e03`.
- Working tree at capture: `clean`.
- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.
- Persistence: `local`; local revision `1`.

## Session and goal

- Session: `sprint-008-approval-lifecycle-implementation`; role: `implementer`.
- Sprint/task: `S008` / `S008-06`.
- Objective: Entregar la implementación local autorizada de Sprint 008 para revisión arquitectónica independiente, manteniendo explícitos los límites de confianza y publicación.

## Authorized scope and references

- S008-01..S008-06 y CA-008-01..CA-008-08 según autorización del Product Owner
- Crear commits locales en feature/sprint-008-approval-lifecycle
- No merge, release, cierre, modificación/publicación de MCP Redis, Sprint 009 o Advanced
- Decisions: (none recorded).
- Acceptance: (none recorded).

## Evidence

- [passed/test] Suite unittest final ejecutada: 322 pruebas pasaron, cero fallos y cero omitidas. (`docs/operations/sprint-008-implementation-evidence.md`)
- [passed/test] Fixtures sintéticos integrados produjeron G1 READY y G2 READY bajo confianza/permiso de prueba; no representan readiness real ni conceden autorización. (`docs/operations/sprint-008-implementation-evidence.md`)
- [informational/artifact] El repositorio GitHub aparece PUBLIC mientras framework.yaml conserva public_distribution_authorized false; por ello la rama no se publicó. (`docs/operations/sprint-008-implementation-evidence.md`)

## Changes and unpersisted information

- `src/specforge/approval_engine.py` — Motor de aprobación OpenSSH v2, revalidación de scope, revocación y observadores read-only filesystem/GitHub.
- `src/specforge/readiness.py` — Integración de evidencia de confianza y permiso en checks aplicables de G1/G2 sin conceder operaciones.
- `tests/test_approval_engine.py` — 22 regresiones focalizadas para compatibilidad, firmas, scope, permisos y CLI.
- `docs/operations/sprint-008-implementation-evidence.md` — Evidencia ejecutada, verificada, reportada y pendiente; no autocertifica aceptación.

## Blockers and pending work

- PUBLICATION_POLICY_MISMATCH — La política canónica mantiene public_distribution_authorized false aunque GitHub reporta el repositorio como público; la rama y Draft PR no pueden publicarse sin resolver el control fuera del código. (owner: Product Owner / repositorio; recovery: Aclarar la autorización y corregir la discrepancia de visibilidad/distribución mediante el procedimiento aprobado; no autoaprobarla desde Sprint 008.)
- TRUST_BOUNDARY_NOT_CONFIGURED — No existe trust store del host configurado ni firma real del Product Owner; las operaciones reales permanecen NEEDS_REVIEW. (owner: Administrador del host / Product Owner; recovery: Establecer la política y clave pública de confianza fuera del control del proceso y generar aprobación firmada válida.)
- MCP_REDIS_EMPIRICAL_PENDING — El checkout MCP Redis no se reabrió para evaluación real y no se autorizó una prueba de publicación. (owner: Product Owner / ejecutor autorizado; recovery: Realizar evaluación desde el checkout real y obtener autorización independiente para cualquier operación externa.)
- Revisión arquitectónica independiente del diff, contratos, gates, límites de confianza y evidencia. (owner: Arquitecto independiente; phase: antes de cualquier publicación, merge o release)
- Resolver el control de distribución pública para habilitar publicación condicionada de rama/Draft PR. (owner: Product Owner; phase: antes de publicar la rama)
- Validar una configuración real de confianza y aprobación del Product Owner fuera de fixtures sintéticos. (owner: Administrador del host / Product Owner; phase: antes de operaciones que requieran autenticidad)
- Evaluar readiness y publicar MCP Redis solo en una actividad separada expresamente autorizada. (owner: Product Owner / ejecutor; phase: autorización empírica futura)

## Constraints

- Presupuesto adicional USD 0.
- Sprint 008 permanece ACTIVE.
- No modificar main, hacer merge, publicar v0.1.1 ni cerrar el sprint.
- No modificar/publicar MCP Redis; no iniciar Sprint 009, Numera MX o Advanced.
- READY de fixtures no autentica personas ni concede permisos; no existe trust store real configurado.

## Next action

Revisión arquitectónica independiente del commit local; antes de publicación remota, el Product Owner debe resolver explícitamente el control public_distribution_authorized false y la discrepancia de visibilidad.

## Integrity and recovery

- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.
- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.
- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.
