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

## Decisiones aprobadas para Sprint 007

El Product Owner aprobó explícitamente el diseño, DC-037..DC-044, las doce tareas y sus pesos, CA-007-01..CA-007-12, y la implementación local del alcance Core de Sprint 007 en la instrucción del 2026-11-28. Se autoriza la rama `feature/sprint-007-bootstrap-engine`, commits, publicación de dicha rama y un Draft PR hacia `main`. No se autoriza merge, cierre del sprint, release, distribución pública, inicialización real del piloto, trabajo Advanced, gasto adicional, infraestructura, workflows, dependencias permanentes nuevas, activación de MCP o llamadas externas de inferencia. Véase el [registro de autorización del Product Owner](../../operations/authorizations/sprint-007-product-owner-approval.md). Esta autorización declarativa no autentica identidad ni sustituye permisos efectivos.

| Decisión | Contenido aprobado |
|---|---|
| DC-037 | Bootstrap debe permanecer neutral al stack y al agente, y orquestar los motores existentes en módulos in-process, separando evaluación, planificación, validación, generación e inicialización. |
| DC-038 | Mantener catálogos canónicos, versionados y extensibles de starters, UI/UX, referencias visuales, providers de funcionalidades y perfiles de generación; priorizar React, Node.js y TypeScript sin excluir otras tecnologías. |
| DC-039 | Reutilizar componentes solo con necesidad, procedencia, revisión fijada, licencia, seguridad, mantenimiento, dependencias, compatibilidad y costos suficientemente evaluados. Desconocido no significa gratuito ni redistribuible. |
| DC-040 | Mantener separadas recomendación, selección aprobada, readiness, autorización y ejecución. Apply requiere aprobación independiente ligada al digest del plan, proyecto, destino, operación y vigencia, además de permisos efectivos. |
| DC-041 | Generar de forma determinista y segura con rutas confinadas, propiedad explícita, hashes, staging, creación exclusiva y detección de conflictos; preservar archivos del usuario y no reportar éxito tras fallos parciales. |
| DC-042 | Cada proyecto generado tendrá identidad, manifiesto, lockfile, instrucciones, gobernanza, continuidad, specs, sprints, skills/adapters seleccionados e historial Git independientes; no dependerá del checkout ni del remoto de SpecForge. |
| DC-043 | Ofrecer inicialización interactiva acotada y perfiles JSON deterministas, reutilizando Discovery y solicitando únicamente los datos obligatorios faltantes o contradictorios; planear no aplica cambios. |
| DC-044 | Verificar empaquetado instalado en aislamiento fuera del checkout y validar tres proyectos independientes. Distinguir generación estructural, resolución de dependencias, compilación, inicio y ejecución funcional; declarar solo lo observado. |

El runtime de SpecForge permanece Python 3.12+ con `argparse`, `jsonschema==4.26.0` y `unittest`; la tecnología del proyecto generado es independiente. La readiness global continúa `blocked`; la readiness manual de Sprint 007 no concede aprobación para aplicar planes a proyectos reales. Los fixtures sintéticos no prueban compatibilidad real de candidatos externos ni satisfacen por sí mismos requisitos de piloto.

## Decisión aprobada para publicar el código propio de SpecForge

El Product Owner aprobó esta decisión el 2026-12-05 después de confirmar que cuenta con los derechos necesarios para distribuir el código propio de SpecForge bajo MIT, respetando las licencias y atribuciones de terceros. Esta decisión se agrega al historial y no edita DC-001..DC-044.

| Decisión | Contenido aprobado |
|---|---|
| DC-045 | Licenciar bajo MIT el código original propio de SpecForge y autorizar su distribución pública. DC-045 sustituye DC-012 únicamente en la licencia y distribución pública del código propio; conserva DC-012 como decisión histórica. Los componentes, fixtures, starters, dependencias, documentación y assets de terceros mantienen sus licencias, avisos y atribuciones aplicables. La autorización cubre reconciliar el estado canónico y publicar `feature/sprint-008-approval-lifecycle` como Draft PR para revisión independiente. No autoriza reescribir historial, mover/modificar el tag o release `v0.1.0`, merge, release `v0.1.1`, cambios de visibilidad remotos, MCP Redis, Numera MX, Sprint 009 ni Advanced. Los hallazgos históricos de privacidad/seguridad no se consideran resueltos por esta decisión ni por la visibilidad pública existente. |

## Decisión de assurance proporcional autorizada para Sprint 008

El Product Owner autorizó la adopción e implementación de esta política el 2026-12-06. Es una decisión Core acotada; la aceptación arquitectónica independiente permanece pendiente. Se agrega sin modificar DC-001..DC-045.

| Decisión | Contenido aprobado |
|---|---|
| DC-046 | Usar el recurso canónico versionado `specforge-core-proportional-assurance` 1.0.0, empaquetado con Core y no seleccionable por request, profile, handoff o agente. Permite que registros v1 explícitos con el marcador y scope requeridos sirvan como base declarativa para las operaciones rutinarias locales de la política y decisiones locales G1 limitadas. `git.commit` es una operación local de riesgo 1. Push a rama de desarrollo y creación de Draft PR pueden quedar `AUTHORIZED_TO_ATTEMPT` tras comprobar identidad, remoto, rama, scope, seguridad y rol observable; `effective_permission` sigue `unknown` cuando no sea demostrable y readiness no concede permisos. La respuesta del host/proveedor debe persistirse como evidencia posterior. Merge, release, producción, gasto y acciones destructivas requieren autorización específica y assurance de riesgo 3. Approval v1 permanece no autenticada; Approval v2/OpenSSH/trust store se conservan y la firma se exige según la política. No se reduce ningún control técnico obligatorio ni se habilita ejecución automática. |

Registro y entrega: [autorización Sprint 008 del Product Owner](../../operations/authorizations/sprint-008-product-owner-approval.md), [política de assurance](../proposals/approval-assurance-policy-change.md), [diseño del ciclo de aprobación](../approval-lifecycle-design.md) y [evidencia de implementación](../../operations/sprint-008-implementation-evidence.md). La autorización de implementación no es aceptación arquitectónica independiente ni permiso efectivo de un host/proveedor.
