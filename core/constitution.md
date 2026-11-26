# SpecForge Constitution — propuesta definitiva

Estado: propuesta S001-01; requiere revisión arquitectónica y aprobación del PO. “MUST/DEBE” y “MUST NOT/NO DEBE” son requisitos normativos. Excepciones requieren alcance, motivo, vigencia y aprobador.

| ID | Principio / requisito | Excepción y responsable | Cumplimiento |
|---|---|---|---|
| CF-001 | Spec-driven: toda tarea de implementación DEBE referir requisito, aceptación, plan y evidencia. | Fix urgente con registro posterior aprobado por PO. PO scope. | Política documental; futuro validador de referencias; significado por revisor. |
| CF-002 | Git ES fuente de verdad para specs, decisiones, estado y evidencia; memoria/chat/índice son derivados. | Ninguna para estado canónico. | Política; validación determinista futura de commit/rutas. |
| CF-003 | Stack, deployment y agente DEBEN poder cambiar mediante config/adapters explícitos. | Límite impuesto por host se documenta. Arquitecto es dueño. | Arquitectura documental; paridad de adapters empírica en 006. |
| CF-004 | Esfuerzo, dependencias y pruebas DEBEN ser proporcionales a riesgo, madurez y uso. | PO aprueba assurance mayor con motivo. | Política y revisión; sin metas arbitrarias de cobertura. |
| CF-005 | Gasto adicional no excede presupuesto aprobado; baseline inicial USD 0. | Nuevo gasto requiere autorización expresa del PO. | Política/registro manual; controles de plataforma solo si verificados. |
| CF-006 | Seguridad por defecto: mínimo privilegio, fixtures sintéticos, sin secretos en Git, autorización para acciones externas/destructivas. | Excepción con alcance, caducidad, dueño y controles. | Política; checks deterministas posibles; enforcement real de host/plataforma. |
| CF-007 | Roles se configuran por proyecto, no por condicionales de marca en Core. | Adapter puede usar configuración específica de superficie. | Schema/revisión; prueba empírica en 006. |
| CF-008 | Contexto y decisiones SE PERSISTEN incrementalmente con commit/ruta y checkpoint recuperable. | Contexto no persistido se declara no recuperable. Implementer checkpoint. | Política/plantilla; checks de referencias luego. |
| CF-009 | Progreso suma tareas aceptadas con evidencia; separar cobertura, validación y aceptación. | Ninguna excepción a evidencia para “done”. Reviewer acepta. | Verificador futuro; aceptación semántica independiente. |
| CF-010 | Reuse before build; fijar origen, licencia, versión, dependencias y permisos externos. | Construir si no hay componente apto o costo/riesgo total es menor. PO aprueba. | Registry/revisión; instalación con autorización. |
| CF-011 | Readiness gate DEBE pasar antes de implementar; bloqueo declara causas. | Excepción urgente escrita y aprobada por PO. | Política; check determinista donde sea mecánico; revisión humana para semántica. |
| CF-012 | Core DEBE ser local-first, sin servicio remoto obligatorio; integrations opcionales. | Proyecto elige remoto explícitamente y PO acepta datos/costo. | Criterio arquitectónico y aceptación local. |
| CF-013 | Proyectos generados son repos independientes; bootstrap NO sobrescribe custom files silenciosamente. | Migración con plan y autorización. | Core debe preflight, validar raíz y rechazar colisiones sin escritura parcial. |
| CF-014 | Advanced NO se vuelve dependencia Core sin evidencia y aprobación nueva. | Promoción vía ADR/roadmap revisado. | Límite documental Core/Advanced. |

Niveles de cumplimiento:
- Política documental: regla para revisión; no fuerza ejecución.
- Control determinista: validador posterior comprueba propiedad finita; no implica estar implementado hoy.
- Control de plataforma: sandbox, ACL, permisos, budgets; debe verificarse en el entorno. Texto de prompt/constitución nunca es frontera de seguridad.

Base aprobada: [DC-001..DC-010](../docs/architecture/adr/0001-approved-baseline.md). Esta propuesta no crea decisión de runtime o licencia.
