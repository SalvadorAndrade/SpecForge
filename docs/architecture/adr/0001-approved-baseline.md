# Línea base aprobada — DC-001 a DC-010

Estado: DC-001..DC-010 aprobadas por el Product Owner el 2026-11-25 mediante el encargo original de baseline. Registro canónico; esas decisiones por sí solas no cerraron Sprint 000 ni autorizaron Sprint 001 o implementación. Sprint 000 se cerró después mediante su checkpoint y merge. Las decisiones separadas DC-011..DC-014 registradas abajo aprueban nuevas decisiones arquitectónicas, no la implementación funcional. Revisión histórica de baseline: PR #1, commit 434786ead2532025a7283542aadfb126db103852.

| Decisión | Contenido aprobado |
|---|---|
| DC-001 | Git como fuente de verdad. |
| DC-002 | Agent Skills como formato estándar de intercambio. |
| DC-003 | Separar SpecForge Core de SpecForge Advanced. |
| DC-004 | Numera MX como primer proyecto piloto independiente. |
| DC-005 | Memoria remota, MCP y hooks opcionales. |
| DC-006 | Presupuesto adicional inicial de $0 USD. |
| DC-007 | Incorporar gobernanza del consumo de IA. |
| DC-008 | GoalSpec permanece como candidato no identificado y no bloqueante. |
| DC-009 | Seleccionar skills y starters según requisitos de cada proyecto. |
| DC-010 | Adoptar roadmap acelerado hacia Core v0.1.0. |

Aplicación: [arquitectura](../overview.md), [roadmap](../../planning/roadmap.md), [trazabilidad](../../specifications/architecture-traceability.md), [AI Resource Governance](../ai-resource-governance.md). Cambios futuros requieren registrar motivo, impacto y aprobación; conservar historial en Git.

## Decisiones pendientes y fase responsable

| Pendiente | Fase/sprint | Evidencia para decidir |
|---|---|---|
| Licencia pública SpecForge | Después de validar Core mediante Numera MX | Intención de distribución, contribuciones, componentes y revisión legal |
| Stack Numera MX | Discovery del piloto / evaluación 004 | Usuarios, requisitos, riesgos y despliegue |
| Starter Numera MX | Evaluación 004, confirmación antes del piloto | Matriz de encaje, licencia, dependencias y costo |
| Herramientas externas definitivas | Evaluación 004 y adaptadores 006 | Revisión por proyecto y aprobación |
| Cuota GitHub y límites Codex | Gobernanza 004, antes de uso dependiente de cuota | Entitlement verificable por owner; si no existe acceso, dato desconocido y límite manual |

## Decisiones aprobadas por el Product Owner tras la primera revisión de arquitectura

Las decisiones siguientes se agregan sin cambiar DC-001 a DC-010. Aprobadas por el Product Owner el 2026-11-25; los contratos declarativos aún requieren aceptación arquitectónica. No autorizan implementación funcional de Sprint 002 ni distribución pública.

| Decisión | Contenido aprobado |
|---|---|
| DC-011 | SpecForge Core usará Python 3.12 o superior. La CLI inicial usará `argparse`; el empaquetado se describirá con `pyproject.toml`; las pruebas iniciales usarán `unittest`; Git y filesystem son la persistencia. No se implementa todavía la CLI ni módulos. |
| DC-012 | Diferir la selección de licencia pública hasta después de validar Core mediante Numera MX. El repositorio de SpecForge permanece privado y no se autoriza distribución pública. No agregar una licencia open source ni inferir derechos de distribución. |
| DC-013 | JSON es el formato canónico de contratos estructurados; Markdown es el formato documental. YAML puede mantenerse para configuraciones existentes o cuando una herramienta externa lo requiera. |
| DC-014 | Validación local y proporcional: priorizar biblioteca estándar, dependencias mínimas y pruebas según riesgo; CI no es obligatorio. Cada dependencia, formato y control debe justificarse por necesidad observada. |

Aplicación: [constitución](../../../core/constitution.md), [arquitectura](../overview.md), [runtime](0002-runtime-proposal.md), [licencia](0003-license-proposal.md), [formato del manifiesto](../project-manifest.md), [validación](../../quality/validation-strategy.md) y [AI Resource Governance](../ai-resource-governance.md). La decisión DC-012 difiere la licencia; no cambia la titularidad, agrega licencia implícita ni autoriza publicación. Cualquier cambio requiere una decisión posterior del PO.

## Decisiones aprobadas para Sprint 004

El Product Owner aprobó expresamente este diseño arquitectónico y su implementación dentro del alcance de Sprint 004 el 2026-11-27. Esta autorización cubre trabajo local, commits, publicación de `feature/sprint-004-advisors-cost-governance` y un Draft PR hacia `main`; no autoriza merge, cierre del sprint, inicio de Sprint 005, gasto adicional, servicios, infraestructura, workflows ni distribución pública. Las decisiones no modifican DC-001..DC-014.

| Decisión | Contenido aprobado |
|---|---|
| DC-015 | Usar un motor de evaluación multicriterio compartido y determinista para producir comparaciones explicables. |
| DC-016 | Evaluar stacks completos y combinaciones compatibles de componentes, no lenguajes aislados. |
| DC-017 | Mantener catálogos versionados con evidencia fechada; un valor desconocido nunca equivale a costo cero. |
| DC-018 | Separar recomendación, aprobación, readiness, autorización y ejecución. |
| DC-019 | Gobernar costos CI/CD mediante cuotas compartidas, datos de entitlement y escenarios reproducibles. |
| DC-020 | Mantener la gobernanza de IA neutral al proveedor, con límites de trabajo y escalamiento explícitos. |
| DC-021 | Comparar reutilización y construcción propia por costo total, compatibilidad, seguridad, licencia y mantenimiento. |

Aplicación: [plan Sprint 004](../../planning/sprints/sprint-004.md), [readiness manual](../../operations/readiness-sprint-004.md), contratos JSON y operación local. Los catálogos no habilitan instalaciones, conexiones, gastos, aprobaciones ni acciones externas.

## Decisiones aprobadas para Sprint 005

El Product Owner aprobó expresamente el diseño arquitectónico, DC-022..DC-028, los criterios CA-005-01..CA-005-10 y la implementación local del Sprint 005 en su instrucción del 2026-11-27. La autorización cubre la rama `feature/sprint-005-specs-sprints-progress`, commits locales, su publicación y un Draft PR hacia `main`. No autoriza merge, cierre del sprint, planificación o inicio de Sprint 006, gastos adicionales, dependencias permanentes, servicios, infraestructura, workflows, APIs externas, MCP ni ejecución externa. La evidencia declarativa de alcance está en [registro de autorización](../../operations/authorizations/sprint-005-product-owner-approval.md); no autentica identidad ni sustituye permisos efectivos.

| Decisión | Contenido aprobado |
|---|---|
| DC-022 | Mantener trazabilidad explícita REQ → SPEC → AC → TASK → TEST → EVD → REVIEW. |
| DC-023 | Derivar estados efectivos desde transiciones versionadas y preservar el historial canónico. |
| DC-024 | Vincular evidencia y aceptación independiente a revisiones, artefactos y commits; invalidar de forma selectiva. |
| DC-025 | Calcular progreso ponderado y mostrar implementación, verificación, aceptación, cobertura, readiness y bloqueos por separado. |
| DC-026 | Declarar dependencias explícitas y seleccionar de forma determinista la siguiente actividad disponible, sin ejecutarla. |
| DC-027 | Integrar G3 como evaluación de preparación/cierre, separada de autorización y merge. |
| DC-028 | Referenciar los contratos existentes de recursos de IA, CI/CD y Context Engine, sin duplicarlos. |

La implementación permanece local-first, de solo lectura por defecto, sin efectos externos y con presupuesto adicional USD 0. Las evaluaciones y roles declarados no autentican personas ni conceden permisos.

## Decisiones aprobadas para Sprint 006

El Product Owner aprobó expresamente el diseño, DC-029..DC-035, las diez tareas y criterios de Sprint 006, así como implementación local, commits, publicación de `feature/sprint-006-agent-adapters-skills` y un Draft PR. No se autorizaron merge, cierre, planificación/implementación de Sprint 007, instalación automática de agentes/skills externas, activación MCP, servicios, gasto, cambios de configuración global ni lanzamiento autónomo de agentes. La [autorización registrada](../../operations/authorizations/sprint-006-product-owner-approval.md) conserva el alcance declarado y no autentica identidad o permisos efectivos.

| Decisión | Contenido aprobado |
|---|---|
| DC-029 | Mantener adaptadores delgados por agente; el Core permanece independiente del proveedor. |
| DC-030 | Versionar capacidades por superficie y distinguir soporte documentado de verificación empírica. |
| DC-031 | Usar Agent Skills como formato común y cargar instrucciones de forma progresiva. |
| DC-032 | Seleccionar skills por necesidad, procedencia, compatibilidad, licencia y riesgo. |
| DC-033 | Mantener MCP opcional, inactivo por defecto y sujeto a privilegio mínimo. |
| DC-034 | Validar continuidad entre agentes mediante sesiones reales y artefactos CACCP neutrales. |
| DC-035 | Producir proyecciones reproducibles, detectar conflictos y no sobrescribir personalizaciones ni cambiar configuración global automáticamente. |

La política conserva DC-001..DC-028 y CF-001..CF-019. La autorización cubre únicamente el alcance descrito en Sprint 006 y no convierte soporte documentado, habilidad disponible, aprobación declarada o plan MCP en autorización técnica.

El Product Owner aprobó DC-036 y los cambios limitados a CA-006-03 y CA-006-08 el 2026-11-28. Los pesos originales se conservan. Las fases de Claude Code no disponibles se registran `DEFERRED_UNAVAILABLE`, nunca PASS; la decisión no permite inferir paridad ni autoriza gasto, merge, cierre o Sprint 007. Consulte la [adenda de autorización](../../operations/authorizations/sprint-006-product-owner-approval.md).

| Decisión | Contenido aprobado |
|---|---|
| DC-036 | Validar empíricamente interoperabilidad solo cuando exista una sesión real y autorizada dentro de límites aprobados. Si el agente requerido no está disponible sin recurrir a cuenta prohibida o costo nuevo, y el PO autoriza el diferimiento, registrar solo esa fase como `DEFERRED_UNAVAILABLE`. No marcarla PASS/FAIL ni inferir compatibilidad entre proveedores. El diferimiento no concede permisos ni amplía presupuesto. |
