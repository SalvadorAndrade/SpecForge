# Sprint 004 — Delivery Evidence

## Estado y alcance

La rama autorizada es `feature/sprint-004-advisors-cost-governance`, basada en `main` `7feaf3224172603ab931a03fe0e62187d6e98016`. El Product Owner autorizó el diseño, DC-015..DC-021, implementación local, commits, publicación de esta rama y un Draft PR. El [PR #5 está abierto como Draft](https://github.com/SalvadorAndrade/SpecForge/pull/5), con base `main`; el SHA final y los identificadores vigentes de Context Engine se conservan en su cuerpo. No se autorizó merge, cierre del sprint ni Sprint 005. El Sprint 004 sigue **activo**, con implementación local completa y aceptación arquitectónica independiente pendiente. `framework.yaml` conserva la readiness global `implementation: blocked`; Sprint 005 continúa `not_started`.

La evaluación es local, determinista y de solo lectura. No toma decisiones finales, no cambia el manifiesto, no concede aprobaciones/permisos, no ejecuta infraestructura ni servicios. El presupuesto adicional autorizado y utilizado es **USD 0**.

## Decisiones y preparación

El registro canónico [ADR de baseline](../architecture/adr/0001-approved-baseline.md) conserva DC-001..DC-014 y agrega, sin modificarlas:

| Decisión | Registro |
|---|---|
| DC-015 | Motor de evaluación multicriterio compartido y determinista |
| DC-016 | Comparar stacks completos y combinaciones compatibles |
| DC-017 | Catálogos con evidencia fechada; UNKNOWN nunca equivale a costo cero |
| DC-018 | Separar recomendación, aprobación, readiness y ejecución |
| DC-019 | Cuotas CI/CD compartidas y escenarios de consumo |
| DC-020 | Gobernanza de IA neutral al proveedor, con límites y escalamiento |
| DC-021 | Comparar reutilización y construcción propia por costo total, compatibilidad, seguridad y licencia |

La aprobación del PO cubre únicamente el alcance de este sprint y la rama/PR indicados; no amplía autorizaciones externas. La preparación manual de Sprint 004 se conserva en [readiness específica](readiness-sprint-004.md). La preparación no es un motor de readiness automatizado ni altera el bloqueo global.

## Matriz de tareas ponderadas

La suma de pesos es 100%. El estado siguiente informa implementación y evidencia del implementador; no equivale a aceptación arquitectónica independiente.

| Tarea | Peso | Evidencia entregada | Estado de implementación |
|---|---:|---|---|
| S004-01 — Contratos y catálogos | 10% | Esquemas JSON versionados Draft 2020-12 y catálogos canónicos con evidencia fechada, desconocidos explícitos y procedencia | Completa; revisión independiente pendiente |
| S004-02 — Motor multicriterio | 15% | Validación semántica, límites obligatorios, compatibilidad, Decimal, cobertura, desconocidos y empates reproducibles | Completa; revisión independiente pendiente |
| S004-03 — Stack Advisor | 15% | Tres proyectos sintéticos independientes con recomendaciones diferenciadas | Completa; revisión independiente pendiente |
| S004-04 — Deployment Advisor | 10% | Alternativas de deployment, aplicabilidad y compatibilidad explícitas | Completa; revisión independiente pendiente |
| S004-05 — Starter Advisor y reutilización | 15% | Catálogo con fuentes oficiales/pins, matriz funcional y alternativa explícita sin starter externo | Completa; revisión independiente pendiente |
| S004-06 — CI/CD Governance | 10% | Escenarios bajo/base/alto, cuotas compartidas desconocidas, precios por runner, costo incremental y auditoría de cambios | Completa; revisión independiente pendiente |
| S004-07 — AI Resource Governance | 10% | Plan acotado neutral al proveedor, presupuesto, incertidumbre, límites, escalamiento y parada | Completa; revisión independiente pendiente |
| S004-08 — Integración Manifest/Readiness | 5% | Integración aditiva para decisión consciente “sin starter”; aprobación, readiness y ejecución continúan separadas | Completa; revisión independiente pendiente |
| S004-09 — Pruebas y regresiones | 5% | Conserva las 112 pruebas anteriores y añade 32 regresiones H004 | Completa localmente; 144 aprobadas |
| S004-10 — Docs, CLI y continuidad | 5% | CLI, documentación, fixtures y wheel verificado; checkpoint/handoff final se generarán después de publicar | Implementada; recuperación final posterior a publicación pendiente |

## Matriz de aceptación CA-004

Los estados describen evidencia preparada para el revisor. El implementador no autocertifica aceptación arquitectónica.

| Criterio | Evidencia en esta entrega | Estado para revisión |
|---|---|---|
| CA-004-01 | 13 esquemas verificados contra Draft 2020-12; fixtures y catálogo versionado/procedente, UNKNOWN explícito | Evidencia preparada; arquitecto pendiente |
| CA-004-02 | Regresiones para pesos, duplicados, no finitos, restricciones, compatibilidad, cobertura, desconocidos y empates | Evidencia preparada; arquitecto pendiente |
| CA-004-03 | Fixtures A/B/C producen tres recomendaciones diferenciadas con puntajes sintéticos y limitaciones declaradas | Evidencia preparada; arquitecto pendiente |
| CA-004-04 | Deployment `NOT_APPLICABLE` cuando no aplica y casos compatibles/incompatibles evaluados | Evidencia preparada; arquitecto pendiente |
| CA-004-05 | Fuentes/pins, licencia y funcionalidades con estado por propiedad; evidencia incompleta produce `NEEDS_REVIEW`; “sin starter externo” distinto de “indeciso” | Evidencia preparada; arquitecto pendiente |
| CA-004-06 | Cálculo Decimal reproducible por runner, escenarios, cuota compartida, almacenamiento separado, unknowns y rechazo contra USD 0 | Evidencia preparada; arquitecto pendiente |
| CA-004-07 | Plan de IA neutral; UNKNOWN no se interpreta como cuota disponible y no autoriza gasto/ejecución | Evidencia preparada; arquitecto pendiente |
| CA-004-08 | Contratos Manifest/Readiness extendidos mínimamente; no se muta manifiesto ni se evaden controles mínimos | Evidencia preparada; arquitecto pendiente |
| CA-004-09 | `.venv/bin/python -m unittest discover -s tests -q`: 144 aprobadas, 0 fallidas, 0 omitidas; conserva las 112 anteriores | Ejecutado; pendiente revisión arquitectónica |
| CA-004-10 | Comandos CLI, documentación, enlaces, wheel y ejecución `--version` desde fuera del checkout; checkpoint/handoff y recuperación posteriores a publicación | Evidencia local reproducida; verificación final CACCP pendiente tras publicar |

## Matriz de remediación H004

| Hallazgo | Remediación y evidencia | Estado del implementador |
|---|---|---|
| H004-01 — Semántica de evidencia | `advisors.py` valida dominio, sujeto, dimensión, ámbito `supports`, vigencia, estado y consistencia de evidencia; unknown, negativa, insuficiente, futura, obsoleta o sintética para proyecto real no confirma; candidatos excluidos no compiten. Regresiones adversariales en `tests/test_sprint004_advisors.py`. | Corregido y probado; aceptación independiente pendiente |
| H004-02 — Costos CI/CD | `governance.py` separa costo bruto, consumo ajeno, cuota compartida, overage total baseline/proposed y delta incremental con Decimal/tarifas SKU; audit conserva matriz aun bloqueado y admite baseline vacío; almacenamiento/account usage no observado queda unknown. Regresiones para excesos previos, deltas positivos/negativos/cero, runners, almacenamiento y baseline vacío. | Corregido y probado; aceptación independiente pendiente |
| H004-03 — Política CI/CD por riesgo | Contexto de tipo/madurez/riesgo/actividad, controles locales y remotos, deployment/protecciones, proyección Discovery/Manifest digest-bound, controles mínimos proporcionales y recuperación por gaps/weakening/duplication/unknown impact. Pruebas incluyen MVP sensible y baseline inseguro; no se crean workflows. | Corregido y probado; aceptación independiente pendiente |
| H004-04 — Presupuestos/aprobaciones | Presupuesto adicional predeterminado USD 0; importes solicitados y declarados separados; importes positivos reales requieren la evidencia compartida de aprobación con proyecto, alcance, monto, vigencia y destino. Simulaciones positivas están marcadas; reportes no conceden autorización ni ejecución. | Corregido y probado; autenticidad y permisos efectivos permanecen no verificados |
| H004-05 — Gobernanza de IA | Estimación Decimal por unidad/escenario/moneda con fuente, fecha, tarifa y digest; capacidad y cuota requieren observación vigente con integridad local; esfuerzo requerido separado de disponibilidad; unknown/insuficiente escala a revisión; límites/reintentos explícitos. | Corregido y probado; no hay llamadas, runtime ni monitor de cuota |
| H004-06 — Vigencia/procedencia | `evaluated_on` gobierna evidencia de catálogos, tarifas, cuota y capacidades; observaciones futuras o no actuales no respaldan recomendación/costo vigente. Los reportes de costo contienen identidad, versión, fecha y digest del catálogo. Pins inmutables se distinguen de hechos comerciales mutables. | Corregido y probado con fechas fijas; autenticidad de fuentes no se certifica |
| H004-07 — Empaquetado | Wheel construido con setuptools ya disponible (`84.2.1`) desde copia temporal fuera del checkout; 35 recursos cotejados byte a byte; incluye módulos, esquemas, catálogos, Project Manifest Schema canónico y entry point. `python -m specforge --version` ejecutado desde directorio ajeno al checkout, usando el wheel por `PYTHONPATH`. | Construcción/ejecución aislada aprobadas; instalación limpia en entorno nuevo no ejecutada |

## Arquitectura implementada

- `src/specforge/advisors.py`: evaluación compartida determinista, comparación por criterios, restricciones obligatorias, compatibilidad, cobertura/estado de evidencia e identidad del resultado.
- `src/specforge/governance.py`: estimación/auditoría CI/CD con `Decimal`, y planificación acotada de IA. No realiza llamadas remotas ni ejecuta planes.
- `src/specforge/cli.py`: `specforge advise {stack,deployment,starter,architecture}`, `specforge cicd {estimate,audit}` y `specforge ai plan`, todos con JSON estructurado. Se mantienen los comandos anteriores de contexto, manifest y readiness.
- `src/specforge/schemas/`: cinco contratos JSON nuevos; los catálogos canónicos están en `src/specforge/catalogs/`. No se mantiene una copia YAML divergente.
- `schemas/project-manifest.schema.json`, `src/specforge/manifest.py` y `src/specforge/readiness.py`: distinción mínima entre starter `undecided` y una decisión aprobada `none`; no se elimina la obligación de cumplir gates funcionales o de seguridad.
- `tests/fixtures/sprint-004/`: proyectos sintéticos A/B/C, caso de deployment no aplicable, CI/CD con cuota compartida desconocida y plan IA acotado.

Las recomendaciones devuelven propuesta, no aprobación ni readiness. Los candidatos incompatibles se excluyen antes de puntuar. Datos obligatorios desconocidos, evidencia insuficiente, empates o cobertura materialmente distinta impiden una recomendación confirmada. El resultado no se persiste automáticamente.

## Catálogos, procedencia y ejemplos

El catálogo técnico versionado contiene 23 candidatos y 96 registros de evidencia; SHA-256 actual `cdf09addf09a7c8976906c0053e94b8b277d91ef7bb5c52d3691ad6eb84a2840`. El catálogo de tarifas CI/CD tiene SHA-256 `4e60ca3b5413c4889caa4bf10e7022adc61786cbcda509f6aa426f1ad8fc9217`. Los desconocidos se representan explícitamente. Las fuentes externas de starters fueron páginas/repositorios oficiales con revisión fechada y pins de commit cuando estaban disponibles. No se clonó, descargó, instaló ni ejecutó código de terceros. Licencias, seguridad, compatibilidad y costos sin evidencia suficiente permanecen `UNKNOWN` y no pasan a selección confirmada. Los detalles, fuentes, limitaciones y fórmulas se documentan en [asesores y gobernanza de costos](../architecture/advisors-and-cost-governance.md).

Resultados reproducidos en los fixtures sintéticos, no aplicables a Numera MX ni a un proyecto real:

| Fixture | Comparación sintética | Resultado observado |
|---|---|---|
| A — SaaS web inspirado en Numera MX | TypeScript/Node web frente a PHP/Laravel web | TypeScript/Node web `4.70` frente a `3.30`; `RECOMMENDED` |
| B — lealtad móvil | Cliente móvil frente a web; QR/backend/Wallet como requisitos del escenario | Cliente móvil `4.80`; web excluida por incompatibilidad declarada en el fixture |
| C — automatización local | Python local/offline frente a Python web | Automatización local `4.90`; web excluida por incompatibilidad declarada en el fixture |

Los puntajes y evidencias de A/B/C son datos de fixture, no benchmarks ni investigación comparativa de ecosistemas. La alternativa sin starter externo es una decisión explícita; no equivale a starter faltante, ni satisface por sí misma requisitos funcionales o de seguridad.

## Costos y recursos de IA

- El snapshot de precios GitHub Actions tiene fecha 2026-11-27, tasas por SKU y fuentes oficiales en el documento de asesores. El plan/entitlement de la cuenta, uso compartido real, cuota disponible, configuración y hard stops **no fueron inspeccionados**.
- La fixture CI/CD propone 90 minutos base y `USD 0.18` de costo bruto de cómputo a las tasas incluidas. El costo incremental pagadero queda `null` y el resultado es `NEEDS_REVIEW`, porque cuota/uso compartido de la cuenta son desconocidos. El almacenamiento se modela separado; su overage incremental es desconocido si no hay evidencia de la cuota compartida.
- La fixture AI produce `NEEDS_REVIEW` por cuota/capacidades del host desconocidas. Los límites de iteraciones incluyen reintentos; se rechazan más de dos reintentos. No hay monitor de consumo ni API de proveedor.
- La estimación no autoriza ejecución remota. Un gasto positivo o desconocido con presupuesto adicional USD 0 no se convierte en permiso. Ningún workflow CI/CD se generó o ejecutó.

## Validación ejecutada

Entorno local ya existente: Python `3.12.13`, `jsonschema==4.26.0`, `setuptools==84.2.1`; no se instaló ni añadió ninguna dependencia. El wheel se construyó con el backend ya declarado, desde una copia temporal fuera del checkout. Se cotejaron 35 módulos/recursos contra sus bytes canónicos, se confirmó el Project Manifest Schema y el entry point `specforge = specforge.cli:main`; desde un directorio ajeno al checkout, Python importó el wheel por `PYTHONPATH` y ejecutó `python -m specforge --version` (`specforge 0.0.1.dev0`). Esto no equivale a una instalación limpia en un entorno nuevo, que permanece pendiente.

| Validación | Comando/alcance | Resultado |
|---|---|---|
| Suite completa | `.venv/bin/python -m unittest discover -s tests -q` | 144 pruebas; 144 aprobadas, 0 fallidas, 0 omitidas |
| Sintaxis/bytecode | `.venv/bin/python -m compileall -q src tests` | Aprobado |
| Esquemas | `Draft202012Validator.check_schema` sobre Project Manifest y todos los esquemas de `src/specforge/schemas/` | 13 válidos |
| Fixtures positivos | `FormatChecker` directo sobre cuatro escenarios de asesores, CI/CD, AI, checkpoint y handoff | 8 válidos; regresiones negativas/semánticas en suite completa |
| Catálogos | Validación semántica de candidato; hashes SHA-256 listados arriba | 23 candidatos y 96 evidencias; catálogo de tarifas versionado y fechado |
| CLI | `advise stack/deployment/starter/architecture`, `cicd estimate/audit`, `ai plan`, en JSON | 7 ejecutados; salidas esperadas (`RECOMMENDED`, `NOT_APPLICABLE` o `NEEDS_REVIEW`); pruebas de error y compatibilidad en unittest |
| Empaquetado | Wheel setuptools, contenido y comparación byte a byte; ejecución fuera del checkout | Aprobado; 35 recursos; no se afirmó instalación limpia |
| Compatibilidad anterior | CLI, Context Engine, Manifest, Discovery y Readiness dentro de suite completa | Sin regresiones observadas |
| Enlaces Markdown relativos | Escaneo de 79 documentos Markdown del repositorio | 205 referencias relativas; 0 rotas |
| Secretos/rutas personales | Escaneo por claves privadas, tokens GitHub, credenciales de servicios, rutas de usuario y checkout | 17 archivos cambiados; 0 coincidencias |
| `git diff --check` | Árbol completo | Aprobado después de quitar una línea final en blanco |
| Workflows, infraestructura y dependencias | Inspección de diff y `pyproject.toml` | Sin nuevos workflows, infraestructura ni dependencias |

El cuerpo del Draft PR conserva el reporte final de continuidad y publicación: URL/estado, SHA final, identificadores de checkpoint/handoff, restore `READY`, context-audit `READY`, handoff `VALID`, hash del puntero y límites de verificación remota. Esta evidencia no constituye aceptación arquitectónica; CA-004-10 queda sujeto a revisión independiente.

## Trazabilidad global y pendientes

Los estados globales se conservan sin ampliarlos por documentación o resultados sintéticos:

- **AC-001:** selección diferenciada parcialmente validada con tres fixtures sintéticos; inicialización real queda pendiente de Sprint 007.
- **AC-002:** recuperación entre conversaciones distintas de ChatGPT sigue pendiente.
- **AC-003:** paridad empírica Codex/Claude sigue pendiente de Sprint 006.
- **AC-004:** aceptado para el alcance Discovery y G0/G1/G2 de Sprint 003; no se extiende a gates futuros.
- **AC-007:** estimación/auditoría local implementada para inputs declarados; entitlement real, enforcement de plataforma y cuentas externas no verificados.
- **AC-008:** conservar la evidencia previa de continuidad; esta entrega no demuestra recuperación entre conversaciones ChatGPT.

Bloqueos/pendientes: aceptación arquitectónica independiente del Draft PR; revalidación de snapshots volátiles antes de una decisión real; evidencia de entitlement y consumo de costos si se evaluara CI remoto; seguridad/licencia/compatibilidad no demostradas para varios componentes; pruebas entre conversaciones ChatGPT y paridad de agentes en sus fases asignadas. No se inicia Sprint 005.

## Fuera de alcance / efectos

No se modificó `main`, no se realizó merge ni se cerró Sprint 004. No se inició Sprint 005. No se crearon workflows, infraestructura, servicios, bases de datos, APIs, MCP, hooks ni dependencia nueva; no se publicaron paquetes; no se conectaron cuentas de proveedores; no se instaló ni ejecutó starter externo; no se invirtió gasto adicional.
