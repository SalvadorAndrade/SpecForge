# Sprint 008 — Reconciliación de distribución pública

**Fecha:** 2026-12-05
**Repositorio:** `SalvadorAndrade/SpecForge`
**Rama:** `feature/sprint-008-approval-lifecycle`
**Presupuesto adicional:** USD 0

## Decisión y autorización

El Product Owner confirmó que cuenta con derechos para licenciar el código propio de SpecForge bajo MIT, respetando licencias y atribuciones de terceros. DC-045 registra esa decisión y sustituye DC-012 solamente respecto a la licencia del código propio y autorización de distribución pública. DC-012 y DC-001..DC-044 permanecen en el historial. El Product Owner autorizó publicar esta rama en el repositorio actual y crear un Draft PR hacia `main` para revisión independiente.

Esta autorización no concede merge, publicación de v0.1.1, cambio remoto de visibilidad, modificación de `v0.1.0`, reescritura de historia, trabajo en MCP Redis, inicialización de Numera MX, Sprint 009, Advanced, nuevas funcionalidades, dependencias o gasto.

## Estado reconciliado

- GitHub reportó el repositorio como público durante la recuperación; la publicación de una rama no cambia esa visibilidad.
- `framework.yaml` registra `visibility: public`, `license: MIT` y `public_distribution_authorized: true`; readiness global permanece `blocked`.
- `LICENSE` aplica a código original propio de SpecForge en el alcance autorizado. No concede derechos sobre dependencias, starters, fixtures, documentación, skills o assets de terceros. `THIRD_PARTY_NOTICES.md` conserva esta separación.
- El tag y release `v0.1.0` se dejan intactos. No se afirma que sus metadatos de empaquetado o assets se hayan reconstruido con esta licencia.
- El informe histórico de preparación pública conserva su captura original y agrega el estado vigente. Metadatos de autor corporativos en historia, coincidencias sintéticas en fixtures y limitaciones de escaneo siguen abiertos. No se afirma que la autorización o esta publicación resuelvan dichos hallazgos.
- El trabajo funcional de Sprint 008 no se modifica en esta reconciliación.

## Validación y evidencia

La suite completa de Sprint 008 fue ejecutada antes de esta actualización y reportó **322 pruebas aprobadas, cero fallas y cero omisiones**. Ese resultado es histórico y no se repite ni se presenta como ejecución de esta actualización. Esta entrega valida solamente los archivos de política, licencia, documentación y continuidad cambiados, junto con revisión del diff, referencias, secretos/rutas de la superficie publicada y limpieza de Git.

La autorización del Product Owner y la declaración de titularidad se registran como reportadas. Este documento no es una verificación legal independiente ni certificación exhaustiva de seguridad.

## Siguiente actividad

Revisión arquitectónica independiente de la rama Sprint 008 y de esta reconciliación. El Draft PR es un medio de revisión; su publicación no autoriza merge, release ni ejecución de MCP Redis.

## Publicación verificada — 2026-12-05

- La rama se publicó mediante push normal, sin force-push, en `origin/feature/sprint-008-approval-lifecycle`.
- Draft PR [#10](https://github.com/SalvadorAndrade/SpecForge/pull/10) está `OPEN`, `isDraft: true`, con base `main` y cabeza `feature/sprint-008-approval-lifecycle`.
- HEAD de la rama al crear el PR: `4f8c9b5e4005d07ec93c55e9ed552438e60b153c`; el remoto coincidió en la verificación.
- `origin/main` se mantuvo en `34c671c600529c43b682cd43e8398360d43bd1ca`. No se publicó a `main` ni se hizo merge.
- El objeto y destino del tag histórico `v0.1.0` permanecen `f588975b8c4f7f904d9e13ef8277ca4da9641a95` y `3129e4f6f0ff7c98617d803f8213039d31a9cb95`; no se modificó la release.
- No se encontró un ruleset de repositorio ni protección de `main` que impida crear la rama o Draft PR. El control anterior de `public_distribution_authorized: false` quedó sustituido por DC-045 aprobado por el Product Owner; la publicación no usó el motor nuevo para autoaprobarse.

El PR permanece Draft para revisión arquitectónica independiente. Los hallazgos históricos de privacidad/seguridad, la trust boundary no configurada y MCP Redis pendiente siguen visibles como limitaciones; no son declarados resueltos por el push.
