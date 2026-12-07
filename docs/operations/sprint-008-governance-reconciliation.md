# Sprint 008 — reconciliación de continuidad y governance

**Estado:** actualización documental para revisión independiente en la rama autorizada `feature/sprint-008-approval-lifecycle`; Sprint 008 permanece activo.
**PR:** [#10](https://github.com/SalvadorAndrade/SpecForge/pull/10), Draft.
**Contexto de entrada:** HEAD `495c49f1b0ca5029a7828f7f606d3d3d9675dec7`, checkpoint `chk-ad51037fe516`, handoff `hof-121c8a697668`.
**Presupuesto adicional:** USD 0.

## Disposición arquitectónica y alcance

El Product Owner comunicó que el dictamen arquitectónico acepta las tres modalidades de continuidad híbrida, la reutilización de checkpoint/handoff y el registro de DEF-001/DEF-002 y FEAT-001 en sus backlogs independientes. Esta sesión implementa normativamente las modalidades en CACCP y en las entradas de adapters, sin asignar una decisión DC nueva.

Se mantiene Sprint 008 dentro de sus tareas y criterios aprobados. DEF-001/DEF-002 continúan como propuesta S009 no autorizada; FEAT-001 continúa como iniciativa futura no planificada ni autorizada. No se modificaron PipelineForge, MCP Redis, código funcional, resultados históricos, tags o releases.

## Cambios documentales

- [CACCP](../../context/protocols/continuity.md) define Bootstrap Transfer obligatorio en la primera colaboración, Remote Recovery como modalidad preferida después y Fallback Transfer si la fuente canónica no puede recuperarse. Los tres usan los artefactos actuales y etiquetas de evidencia.
- [AGENTS.md](../../AGENTS.md), [CLAUDE.md](../../CLAUDE.md), [handoff.md](../../context/protocols/handoff.md) y el [contrato de adapters](../architecture/agent-adapters-and-skills.md) apuntan a esa regla sin duplicar schemas.
- [ADR 0004](../architecture/adr/0004-approval-lifecycle-proposal.md) registra la disposición de continuidad y declara que no altera aprobaciones ni gates.
- La [propuesta de assurance proporcional](../architecture/proposals/approval-assurance-policy-change.md) deja explícitos los posibles cambios a CF-006/CF-011 y G1/G2 que requieren aprobación del Product Owner antes de su adopción o implementación.
- La [evaluación MCP Redis](sprint-008-mcp-redis-evaluation.md) incluye una secuencia mínima de migración basada en CACCP; sigue sin ejecutarse.

## Separación de assurance

El transporte de contexto, la autorización, la autenticidad, el permiso efectivo y la aceptación independiente son comprobaciones separadas. Los resultados actuales de Approval v1, G1/G2 y permisos no se cambian. No hay política de assurance seleccionable por caller/agente ni contrato nuevo en esta entrega. La posibilidad de usar aprobación declarativa para una operación local rutinaria queda **pendiente de aprobación explícita**; hasta entonces se conservan las reglas actuales, incluido `NEEDS_REVIEW` donde se exige autenticidad.

## Evidencia

- **Ejecutada:** `git pull --ff-only origin feature/sprint-008-approval-lifecycle` — la rama ya estaba al día; HEAD de entrada se mantuvo `495c49f…`.
- **Verificada:** remoto `origin` coincide con `SalvadorAndrade/SpecForge`; PR #10 abierto y Draft; la rama remota coincidió con HEAD de entrada. El checkout original de planificación conserva `.playwright-mcp/` sin seguimiento y no se modificó; el trabajo se hizo en el worktree limpio de la rama feature.
- **Verificada:** checkpoint de entrada `chk-ad51037fe516`, digest, 14 referencias y commit de contexto coincidentes. Handoff `hof-121c8a697668` válido, `allowed_operations: []` y `permission_grant: false`.
- **Ejecutada:** `restore --json` y `context-audit --json` desde el CLI disponible. Ambos informan `BLOCKED` por bloqueos activos previos del proyecto; no por corrupción del checkpoint. No se intentó ocultar esos bloqueos.
- **Ejecutada:** `handoff show` — `VALID`; no concede operaciones.
- **Ejecutada:** `git diff --check` pasó; se comprobaron 41 enlaces locales en 12 documentos Markdown modificados/nuevos y no hubo referencias rotas. Los cambios se limitan a Markdown/instrucciones; no se ejecutó unittest.
- **Pendiente:** aprobación del cambio de assurance y revisión arquitectónica del texto actualizado. MCP Redis no se volvió a evaluar ni modificar.
- **No ejecutada:** suite de pruebas; no se modificó código funcional ni schemas.

## Siguiente actividad

El Product Owner debe aprobar, rechazar o acotar expresamente la propuesta de assurance antes de cualquier cambio a su política o contrato. Después, el arquitecto independiente puede revisar el CACCP normativo y confirmar que la actualización documental no altera G1/G2. Mantener PR #10 Draft; no mergear, cerrar S008, iniciar S009/S010 ni ejecutar operaciones en MCP Redis.

## Enmienda posterior — autorización e implementación de assurance proporcional — 2026-12-06

La sección anterior “Separación de assurance” y su siguiente actividad son la captura de la sesión documental previa. Quedan supersedidas, solo para el alcance aprobado abajo, por la autorización final del Product Owner registrada en [autorización canónica](authorizations/sprint-008-product-owner-approval.md). No se reescribe evidencia histórica.

- Se adoptó una política Core versionada y no seleccionable por el caller; un digest fijado en código hace que una política de paquete modificada falle cerrada. Un agente o perfil no puede escoger una variante menos restrictiva.
- Los registros v1 continúan siendo declaraciones sin autenticidad verificada. La política concede elegibilidad declarativa únicamente a acciones incluidas y con etiquetas completas; Approval v2/OpenSSH/trust store se conserva.
- G1 puede consumir solo las decisiones locales explícitas enumeradas por la política. G2 puede consumir autorización consolidada para implementación/inicialización local, pero sigue exigiendo evidencia vigente de permiso efectivo del filesystem.
- Un `git.commit` es una operación local de riesgo 1; no se clasifica como escritura de GitHub. `git.push` a una rama nombrada de desarrollo y `pull_request.create` pueden producir `AUTHORIZED_TO_ATTEMPT` solo con autorización exacta, identidad/destino/scope y rol observable. Cuando el proveedor no demuestra permiso exacto, `effective_permission` permanece `unknown`, G2 queda `NEEDS_REVIEW`, no se ejecuta la operación automáticamente y el resultado del host/proveedor debe verificarse y conservarse después de cualquier intento autorizado.
- Merge, release, producción, gastos y operaciones destructivas no están incluidos en declaraciones rutinarias y requieren aprobación específica y assurance de mayor riesgo.

La política, el resultado de verificación 1.2.0 y los cambios aplicables a CF-006, CF-011, ADR 0004, G1/G2 y sus pruebas se entregan en esta rama para revisión arquitectónica. No se modificaron MCP Redis ni PipelineForge; CA-008-08 permanece pendiente de validación empírica real. S008 sigue ACTIVE. No se cambian sus seis pesos ni sus ocho criterios.
