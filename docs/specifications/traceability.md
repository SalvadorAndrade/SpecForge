# Trazabilidad de aceptación — H-003

Se preservan íntegros los [AC originales](acceptance.md). Todos están pendientes de validación funcional. Las DC remiten al [registro canónico](../architecture/adr/0001-approved-baseline.md). Fase Core/piloto/Advanced indica responsabilidad, no trabajo iniciado.

| AC | Clasificación | DC | Fase / sprint previsto | Evidencia requerida | Método de validación | Estado | Dependencias |
|---|---|---|---|---|---|---|---|
| AC-001 | Obligatorio Core | 003,009,010 | Core 004/007 | Dos fixtures de stacks y manifiestos independientes | Inicializar y comparar configuración sin stack hardcodeado | Pendiente | Runtime 001; selección 004 |
| AC-002 | Obligatorio Core | 001,005 | Core 002/006 | Checkpoint local, restore en proceso nuevo y luego prueba independiente de conversación con acceso autorizado | Recuperar tarea/commit sin reconstrucción manual | Implementación inicial en Sprint 002; prueba entre conversaciones ChatGPT pendiente | Acceso Git; recuperación autorizada |
| AC-003 | Obligatorio Core | 001,002 | Core 002/006 | Handoff genérico recuperado por proceso independiente; luego prueba Codex/Claude | Continuidad de tarea y aceptación común | Contrato/flujo local inicial en Sprint 002; paridad empírica pendiente en Sprint 006 | Agentes disponibles; protocolo 002 |
| AC-004 | Obligatorio Core | 003 | Core 003 | Fixtures válidos/incompletos y motivos de bloqueo | Verificador determinista rechaza faltantes | Pendiente | Schemas 001 |
| AC-005 | Obligatorio Core | 001,003 | Core 005 | Tareas/pesos/evidencia y cálculo esperado | Recalcular progreso, invalidar evidencia ausente | Pendiente | Specs y criterios |
| AC-006 | Diferido Advanced | 001,003 | Advanced, sin sprint | Casos spec/código divergente y reporte | Introducir drift conocido y comprobar detección | Diferido | Evidencia piloto; definir alcance de auditoría |
| AC-007 | Obligatorio Core | 006,007 | Core 004 | Política de costos, matriz de permisos y límites verificados | Revisar cambios no autorizados y controles aplicables; no prometer control sobre admin | Pendiente | Entitlement y permisos owner; workflow automático diferido |
| AC-008 | Obligatorio Core | 001 | Core 002/006 | Checkpoint anterior y proceso interrumpido/nuevo | Restaurar último estado persistido y declarar trabajo perdido/no persistido | Implementación local inicial en Sprint 002; aceptación independiente pendiente | Persistencia incremental |
| AC-009 | Obligatorio Core | 003,005,006 | Core 007 | Inicialización/validación sin servicio remoto | Demostración local sin infraestructura nueva obligatoria | Pendiente | Runtime y bootstrap |
| AC-010 | Diferido Advanced (upgrade); protección básica obligatoria Core | 003,010 | Core 007 / Advanced sin sprint | Fixture personalizado y hashes; luego prueba de upgrade | Core rechaza colisión sin cambios; Advanced actualiza preservando personalización | Pendiente Core; upgrade diferido | Plan de escritura; diseño de upgrades posterior |
| AC-011 | Obligatorio piloto | 004,009,010 | Piloto tras 007; fixtures Core 007 | SaaS, local y stack distinto en repos independientes con datos sintéticos | Generar/arrancar ejemplos y revisar independencia; Numera es primer piloto | Pendiente | Stack/starters aprobados; licencia; evidencia Core |

AC-011 requiere tres tipos de proyecto: Numera por sí solo no basta. Sus validaciones se incorporarán al plan de piloto sin asignar sprints adicionales ahora. AC-007 valida solo prevención dentro de permisos realmente disponibles; automatización CI se mantiene en Advanced. Ningún criterio se declara satisfecho por existir esta matriz.
