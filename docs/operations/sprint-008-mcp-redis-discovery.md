# MCP Redis — caso de aceptación propuesto para Sprint 008

**Estado:** observación de solo lectura para diseño. No se ejecutó una nueva evaluación de readiness.
**Autorización:** no modificar, publicar, crear una rama o PR, ni cambiar permisos en MCP Redis.
**Alcance del documento:** describir la migración futura sin copiar los registros operativos del proyecto.

## Evidencia y situación observada

* El Product Owner designó MCP Redis como caso real de aceptación de la futura resolución de G1/G2.
* La documentación persistida del proyecto MCP Redis reporta G0 READY, G1 NEEDS_REVIEW por autenticidad/permisos no verificados y G2 BLOCKED al heredar G1 y carecer de observación de permisos efectivos. Este informe no fue reejecutado durante el discovery de Sprint 008.
* La documentación de autorización del proyecto indica que la autorización actual es una declaración, no una firma criptográfica ni una prueba de permisos efectivos. Se conserva como evidencia histórica; no se reinterpretó ni actualizó.
* La revisión del estado remoto de GitHub encontró que el repositorio público MCP Redis no tiene commits ni ramas remotas actualmente. Por ello, no hay una rama remota sobre la cual observar permisos de push o reglas del repositorio. No se creó ni publicó ninguna.
* La revisión local fue read-only. El checkout ya contenía material local sin seguimiento; no se leyó, modificó, movió ni incluyó en los artefactos de SpecForge.

Los resultados anteriores se clasifican como **reportados/documentados**. La verificación actual del repositorio remoto vacío fue ejecutada por este agente. No se declara que G1/G2 estén resueltos ni READY.

## Mapa de migración futuro

| Entrada del caso | Tratamiento propuesto si Sprint 008 se autoriza |
|---|---|
| Project Manifest, Discovery y perfil de readiness | Leer en su checkout original, validar identidad, revisiones y referencias; no copiar datos privados a SpecForge ni a un fixture. |
| Autorizaciones v1 existentes | Preservar bytes e historial. El validador seguirá marcándolas como declaraciones; crear una autorización v2 solo mediante una nueva acción real del Product Owner. |
| Firma y política de confianza | El Product Owner firma el alcance exacto mediante el mecanismo aprobado; las claves públicas y revocaciones se verifican contra política fuera del repositorio MCP Redis. Nunca exportar claves privadas ni tokens. |
| Identidad/permiso del ejecutor | Observar el principal y permisos para la acción exacta con un adapter autorizado. La observación debe indicar fuente, recurso, hora y vigencia. |
| G1 | Recalcular sobre entradas canónicas; solo autenticidad, rol, digest, alcance y vigencia demostrados pueden resolver los checks de aprobación. |
| G2 | Evaluar primero G1; después permisos efectivos aplicables al efecto real. Para el repositorio remoto actualmente vacío, el permiso de publicación no es demostrable. |
| Evidencia y continuidad | Persistir un resumen de hashes/estados en el proyecto propio, no copiar el contenido de MCP Redis. Handoff con allowed_operations vacío. |

## Plan de aceptación sin falsear resultados

1. Obtener autorización independiente para ejecutar una evaluación real en el checkout existente; mantenerla en solo lectura.
2. Verificar referencias y la identidad/estado actuales del proyecto. No cambiar el estado del working tree ni recuperar archivos mediante restore.
3. Evaluar, por separado, declaración v1, firma/trust v2 y permiso observado; registrar cada resultado con su fuente.
4. Ejecutar G1/G2 contra las mismas entradas canónicas y mostrar qué checks cambiaron y por qué.
5. Si falta firma, trust, permiso remoto, freshness o branch de destino, dejar el check en NEEDS_REVIEW/BLOCKED.
6. No publicar MCP Redis ni realizar una operación externa como parte de la prueba.
7. Si un nuevo resultado exige un artefacto en MCP Redis, solicitar una autorización para ese cambio en ese proyecto y no reutilizar la autorización de diseño de SpecForge.

El repositorio remoto vacío significa que no puede usarse hoy como prueba de permiso efectivo de GitHub para publicación. Un fixture sintético puede probar el contrato y los resultados negativos, pero no sustituye la evidencia real de autenticidad o permisos.

## Límites del caso

El proyecto MCP SQL Server aparece en el objetivo del Product Owner como otro proyecto con síntomas semejantes. No se inspeccionó su checkout ni se reejecutaron sus gates en este discovery; su estado es **reportado**, no verificado aquí.

## Nota posterior de assurance — 2026-12-06

La política proporcional autorizada para SpecForge no actualiza esta observación ni autoriza ninguna operación en MCP Redis. Para una futura migración: conservar el v1 como declaración; usar únicamente scopes declarativos expresamente optados para operaciones rutinarias locales; exigir aprobación exacta para cualquier operación externa; registrar permiso GitHub desconocido como desconocido. Si una autorización permite push de desarrollo o Draft PR y el proveedor no puede confirmar permiso exacto por adelantado, `AUTHORIZED_TO_ATTEMPT` solo abre una ruta humana explícita de intento, no concede permiso ni vuelve G2 READY; luego se registra evidencia del resultado del proveedor. Este documento sigue siendo preparación, no ejecución. CA-008-08 permanece pendiente.

Este documento omite commits, rutas locales, contenido fuente, detalles de ACL, valores de aprobaciones y material sin seguimiento del checkout de MCP Redis. Su contenido es una guía de migración propuesta, no una aceptación del producto ni una autorización de publicación.
