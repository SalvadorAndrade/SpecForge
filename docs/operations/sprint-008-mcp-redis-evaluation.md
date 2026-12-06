# Sprint 008 — MCP Redis: evaluación read-only de capacidad

- **Clasificación:** evaluación documental del motor nuevo; no se inspeccionó el checkout local de MCP Redis ni se ejecutó allí readiness.
- **Permiso:** no se publicó, modificó, autorizó ni creó ningún artefacto para MCP Redis.
- **Presupuesto adicional:** USD 0.

## Estado y qué puede resolver el motor

La evidencia previa del proyecto informa G0 READY, G1 NEEDS_REVIEW y G2 BLOCKED. La observación histórica del remoto de GitHub reporta un repositorio público vacío, sin ramas. Estos estados no se recalcularon con el motor nuevo y se conservan como reportados.

| Control | Qué puede verificar Sprint 008 | Estado real de MCP Redis |
|---|---|---|
| Compatibilidad v1 | Lee la autorización histórica como declaración y conserva autenticidad/permisos sin verificar. | El resultado previo permanece reportado; no se convirtió a v2 ni se elevó. |
| G1 con v2 | Puede pasar checks de aprobación solo si se presenta un registro firmado que coincide con el proyecto/repositorio, rol confiable, scope material, sprint/tarea, rama/destino, presupuesto, vigencia y revocación. | No se presentó firma de Product Owner ni una política real externa. G1 real queda sin resolver/NEEDS_REVIEW. |
| G2 local | Puede observar, de solo lectura, permiso del proceso para una ruta local exacta dentro del repositorio. | No se inspeccionó un checkout ni se vinculó una solicitud de permiso. |
| G2 GitHub | Observa la cuenta con gh, rol general y endpoints disponibles. Una creación de repo, push o PR requiere aún permiso de operación/rama. | Remoto históricamente vacío; no existe rama sobre la cual observar push. La creación inicial/permisos organizacionales no se infieren. G2 publicación permanece UNKNOWN o NEEDS_REVIEW. |
| Publicación real | El host o GitHub aplican el permiso cuando la operación ocurre. Readiness nunca publica. | Requiere una actividad separada, con autorización del Product Owner específica para MCP Redis. No está autorizada aquí. |

## Acciones que corresponden al Product Owner/ejecutor

1. El administrador del host establece una trust policy y lista de claves públicas protegidas fuera de la escritura del agente. Si esa frontera no es demostrable, no se presenta firma como autenticación.
2. El Product Owner autoriza y firma un scope v2 real de MCP Redis con destino y operación exactos; la autorización vigente de SpecForge no se reutiliza.
3. Un ejecutor inicia una sesión GitHub autorizada para el repositorio/destino concreto. El CLI puede observar identidad, rol general y reglas; scopes de token o restricciones no observables permanecen NEEDS_REVIEW.
4. El Product Owner autoriza por separado cualquier creación, rama, push o PR real. Solo entonces puede ejecutarse una nueva evaluación read-only contra las entradas canónicas del checkout MCP Redis.

La evaluación de Sprint 008 no crea firmas, no concede permisos, no actualiza resultados de gates de MCP Redis y no proporciona aprobación para publicar.

## Límites

La matriz se deriva del comportamiento de los adaptadores y de la evidencia histórica ya versionada en [discovery de MCP Redis](sprint-008-mcp-redis-discovery.md). No constituye una evaluación real posterior a la implementación ni prueba de permiso. El checkout preexistente con datos locales no fue leído ni modificado.
