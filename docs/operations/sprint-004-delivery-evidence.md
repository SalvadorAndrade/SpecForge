# Sprint 004 — Delivery Evidence

## Estado y alcance

La rama autorizada es `feature/sprint-004-advisors-cost-governance`, basada en `main` `7feaf3224172603ab931a03fe0e62187d6e98016`. El Product Owner autorizó el diseño, DC-015..DC-021, implementación local, commits, publicación, Draft PR y, posteriormente, el cierre y squash merge condicionado a las validaciones finales. El [PR #5 está abierto como Draft](https://github.com/SalvadorAndrade/SpecForge/pull/5), con base `main`; el SHA y el contexto vigente se conservan en su cuerpo. Antes del merge, Sprint 004 permanece **activo**. `framework.yaml` conserva la readiness global `implementation: blocked`; Sprint 005 continúa `not_started` y no está autorizado.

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
| S004-01 — Contratos y catálogos | 10% | Esquemas JSON versionados Draft 2020-12 y catálogos canónicos con evidencia fechada, desconocidos explícitos y procedencia | Implementación completa; aceptada por arquitecto para el alcance revisado |
| S004-02 — Motor multicriterio | 15% | Validación semántica, límites obligatorios, compatibilidad, Decimal, cobertura, desconocidos y empates reproducibles | Implementación completa; aceptada por arquitecto para el alcance revisado |
| S004-03 — Stack Advisor | 15% | Tres proyectos sintéticos independientes con recomendaciones diferenciadas | Implementación completa; aceptada por arquitecto para el alcance revisado |
| S004-04 — Deployment Advisor | 10% | Alternativas de deployment, aplicabilidad y compatibilidad explícitas | Implementación completa; aceptada por arquitecto para el alcance revisado |
| S004-05 — Starter Advisor y reutilización | 15% | Catálogo con fuentes oficiales/pins, matriz funcional y alternativa explícita sin starter externo | Implementación completa; aceptada por arquitecto para el alcance revisado |
| S004-06 — CI/CD Governance | 10% | Escenarios bajo/base/alto, cuotas compartidas desconocidas, precios por runner, costo incremental y auditoría de cambios | Implementación completa; aceptada por arquitecto para el alcance revisado |
| S004-07 — AI Resource Governance | 10% | Plan acotado neutral al proveedor, presupuesto, incertidumbre, límites, escalamiento y parada | Implementación completa; aceptada por arquitecto para el alcance revisado |
| S004-08 — Integración Manifest/Readiness | 5% | Integración aditiva para decisión consciente “sin starter”; aprobación, readiness y ejecución continúan separadas | Implementación completa; aceptada por arquitecto para el alcance revisado |
| S004-09 — Pruebas y regresiones | 5% | Conserva las 144 pruebas anteriores al R1 y añade 15 regresiones dirigidas | Implementación completa; pruebas repetidas localmente, aceptación arquitectónica incluida en el dictamen |
| S004-10 — Docs, CLI y continuidad | 5% | CLI, documentación, fixtures y wheel verificado; continuidad pre- y post-squash | Continuidad sintética y pre-merge verificada; CA-004-10 queda condicionada al cierre real |

## Matriz de aceptación CA-004

Los estados distinguen la aceptación del dictamen arquitectónico comunicado y la condición pendiente de CA-004-10. El implementador registra el dictamen; no lo emite ni lo autocertifica.

| Criterio | Evidencia en esta entrega | Estado de aceptación |
|---|---|---|
| CA-004-01 | Contratos Draft 2020-12; atributos críticos conocidos vinculados a evidencia canónica con dimensión, sujeto, valor, vigencia y alcance | Aceptado en dictamen arquitectónico previo al merge |
| CA-004-02 | Regresiones para pesos, restricciones, compatibilidad parcial, atributos desfavorables/obsoletos y evidencia contradictoria | Aceptado en dictamen arquitectónico previo al merge |
| CA-004-03 | Fixtures A/B/C producen tres recomendaciones diferenciadas con puntajes sintéticos y limitaciones declaradas | Aceptado en dictamen arquitectónico previo al merge |
| CA-004-04 | Deployment `NOT_APPLICABLE` cuando no aplica y casos compatibles/incompatibles evaluados | Aceptado en dictamen arquitectónico previo al merge |
| CA-004-05 | Fuentes/pins, licencia y funcionalidades con estado por propiedad; evidencia incompleta produce `NEEDS_REVIEW`; “sin starter externo” distinto de “indeciso” | Aceptado en dictamen arquitectónico previo al merge |
| CA-004-06 | Cálculo Decimal por runner y escenarios; distingue almacenamiento cero/positivo/desconocido, conserva compute calculable y propaga unknowns al total y delta | Aceptado en dictamen arquitectónico previo al merge |
| CA-004-07 | Plan AI por unidad/moneda y todos los escenarios presentes; presupuesto unknown no se declara verificado; no hay conversión FX ni permisos | Aceptado en dictamen arquitectónico previo al merge |
| CA-004-08 | Integración conserva mínimos; proyección digest-bound también se compara semánticamente con Discovery/Manifest canónicos | Aceptado en dictamen arquitectónico previo al merge |
| CA-004-09 | Suite completa conserva las 144 pruebas previas al R1 y agrega 15 regresiones; 159 aprobadas, 0 fallidas, 0 omitidas | Aceptado en dictamen arquitectónico previo al merge; ejecución local repetida y registrada abajo |
| CA-004-10 | CLI/documentación previas conservadas; enlaces y continuidad R1 verificados con Context Engine tras publicar, incluido el ciclo squash | Condicionado a la verificación posterior al merge; no aceptado aún |

### Dictamen arquitectónico y autorización de cierre (pre-merge)

El Product Owner comunicó el dictamen de segunda revisión independiente sobre el HEAD `34feb74269bc5cadd8c27cf8f255bb706f76afe4`: H004-01..H004-07 y CA-004-01..CA-004-09 aceptados; aceptación ponderada **95%**. CA-004-10 permanece condicionada a validar continuidad y cierre. La revisión arquitectónica fue estática y de solo lectura. El arquitecto no ejecutó independientemente las 159 pruebas ni recalculó los hashes del checkpoint de R1; esos resultados se registran por separado como verificados/ejecutados por el implementador durante este preflight.

El Product Owner autorizó expresamente el cierre y squash merge de PR #5 sujeto a todas las validaciones finales. Esta autorización se aplica solo a Sprint 004 y no autoriza planificar ni implementar Sprint 005. Antes del merge el sprint sigue activo y su aceptación final todavía no es 100%.

### Validaciones finales pre-merge ejecutadas por el implementador

Se verificó el código sin cambios funcionales posteriores al HEAD auditado `34feb74269bc5cadd8c27cf8f255bb706f76afe4`. En ese HEAD se ejecutó `.venv/bin/python -m unittest discover -s tests -q`: **159 pruebas, 159 aprobadas, 0 fallidas, 0 omitidas (46.305 s)**; `.venv/bin/python -m compileall -q src tests` pasó. Además, en el checkout limpio: 13 esquemas pasaron meta-validación Draft 2020-12; 10 fixtures positivos de asesores, CI/CD, IA, Discovery, Manifest y Context pasaron validación estructural/de formato; los comandos CLI de stack, deployment, CI/CD estimate/audit y AI plan produjeron los estados esperados, y la ayuda de starter/architecture se invocó correctamente. El checkpoint/handoff R1 vigente y sus siete referencias se recalcularon y coincidieron; restore/audit/handoff fueron READY/READY/VALID. Después de los cambios documentales pre-merge, `git diff --check` pasó, 205 enlaces Markdown relativos en 81 documentos resolvieron y el escaneo de 65 rutas cambiadas no encontró secretos, credenciales, claves privadas ni rutas personales.

### Reproducción sintética del ciclo squash

En un repositorio temporal independiente se creó `main`, después `feature/squash-continuity`, luego un commit exclusivo de feature `90d3b4f3e13567cead7078050850845fae96bbc3`, y **después** el checkpoint y el handoff. Tras persistir ambos artefactos en `d19b91583f6c6870d576f570938b48428ba6e6f3`, restore/audit/handoff dieron `READY`/`READY`/`VALID`. El squash creó synthetic main `64716018ec5906c85ffa9cc53b0b37d9fa5abf67`; `git merge-base --is-ancestor` confirmó que el `context_commit` original no es ancestro. El contexto previo dio `STALE` en restore y audit con `COMMIT_NOT_ANCESTOR` (también se identificó el cambio de rama del contexto/handoff).

Los bytes históricos permanecieron idénticos: SHA-256 del checkpoint `0aefbe73259c5f5e6beefdabf04278b2ad08e727d48685d0aba148dbf16c82b5`; SHA-256 del handoff `0a2c9412073c0fa57b5101389999646561bd5c55cb47af11270e15993e024300`. Desde synthetic main se generó y persistió checkpoint `chk-ace55d9c3d73` y handoff `hof-029fc6878277`; restore/audit/handoff recuperaron `READY`/`READY`/`VALID`, con `permission_grant: false` y `allowed_operations: []`. El synthetic main final fue `f4361007d10312e95d623b8c17e05c7c0e89985c`. El código de Context Engine no fue modificado para esta prueba y ningún artefacto sintético se incorporó al repositorio real.

## Matriz de remediación H004

El dictamen independiente comunicado por el Product Owner acepta H004-01..H004-07. La revisión estática no ejecutó las pruebas ni recalculó los hashes; los resultados de este preflight son evidencia del implementador.

| Hallazgo | Remediación y evidencia | Dictamen / estado |
|---|---|---|
| H004-01-R1 — Semántica de atributos críticos | `advisors.py` distingue dominio válido de valor suficiente/favorable; compatibilidad parcial no confirma. Evidencia positiva requiere dimensión, sujeto, referencia, estado y vigencia aplicables; evidencia crítica contradictoria mantiene revisión; hechos canónicos obsoletos no sostienen elegibilidad; fallas claras se excluyen antes de competir. Regresiones de partial, atributo negativo, contradicción y hecho obsoleto. | Aceptado por dictamen arquitectónico independiente; cuatro regresiones repetidas por implementador |
| H004-02-R1 — Propagación de almacenamiento desconocido | `governance.py` distingue uso conocido cero/positivo/desconocido y costo por tarifa/uso desconocidos. Compute gross y delta de compute permanecen visibles; total, overage e incremental quedan desconocidos cuando storage null/desconocido afecta esos totales. Dos regresiones ejecutadas. | Aceptado por dictamen arquitectónico independiente; dos regresiones repetidas por implementador |
| H004-03-R1 — Integridad de la proyección CI/CD | Proyección digest-bound se compara semánticamente con identidad/tipo/madurez/riesgo canónicos, referencias confinadas y datos validados por Sprint 003. Fuente sensible queda explícita y mantiene revisión independiente porque Discovery/Manifest carecen de campo estructurado; proyección contradictoria, referencia inexistente, riesgo reducido o simulación con identidad real bloquean. Aprobación declarada de deployment refleja `NEEDS_REVIEW` mientras autenticidad/permisos no se verifican. Cuatro regresiones ejecutadas. | Aceptado por dictamen arquitectónico independiente; cuatro regresiones repetidas por implementador |
| H004-04 — Presupuestos/aprobaciones | Presupuesto adicional predeterminado USD 0; importes solicitados/declarados separados; importes positivos reales reutilizan aprobación compartida y requieren proyecto, alcance, monto, vigencia y destino. | Aceptado por dictamen arquitectónico independiente para el alcance de Core; autenticidad/permisos efectivos siguen fuera de la verificación local |
| H004-05-R1 — Presupuesto integral de IA | Estimación por escenario y moneda; gasto positivo conocido contra USD 0 bloquea; moneda extranjera sin conversión requiere revisión salvo que USD 0 permita concluir que ya excede el límite; presupuesto explícitamente desconocido y escenario seleccionado ausente no se vuelven límites verificados. No se consulta FX/API ni se autorizan ejecuciones. Cinco regresiones ejecutadas. | Aceptado por dictamen arquitectónico independiente; cinco regresiones repetidas por implementador |
| H004-06 — Vigencia/procedencia | `evaluated_on` y digests identifican evidencia/catálogos; fecha futura o snapshot mutable no vigente no respalda recomendación. | Aceptado por dictamen arquitectónico independiente para el alcance de Core; fuentes/capacidades externas no se autentican localmente |
| H004-07 — Empaquetado | Wheel construido con setuptools existente; recursos cotejados y ejecución desde fuera del checkout reportados en entrega previa. | Aceptado por dictamen arquitectónico independiente para el alcance de Core. Instalación completa en entorno nuevo queda pendiente de Sprint 007 |

## Arquitectura implementada

- `src/specforge/advisors.py`: evaluación compartida determinista, comparación por criterios, restricciones obligatorias, compatibilidad, cobertura/estado de evidencia e identidad del resultado.
- `src/specforge/governance.py`: estimación/auditoría CI/CD con `Decimal`, y planificación acotada de IA. No realiza llamadas remotas ni ejecuta planes.
- `src/specforge/cli.py`: `specforge advise {stack,deployment,starter,architecture}`, `specforge cicd {estimate,audit}` y `specforge ai plan`, todos con JSON estructurado. Se mantienen los comandos anteriores de contexto, manifest y readiness.
- `src/specforge/schemas/`: cinco contratos JSON nuevos; los catálogos canónicos están en `src/specforge/catalogs/`. No se mantiene una copia YAML divergente.
- `schemas/project-manifest.schema.json`, `src/specforge/manifest.py` y `src/specforge/readiness.py`: distinción mínima entre starter `undecided` y una decisión aprobada `none`; no se elimina la obligación de cumplir gates funcionales o de seguridad.
- `tests/fixtures/sprint-004/`: proyectos sintéticos A/B/C, caso de deployment no aplicable, CI/CD con cuota compartida desconocida y plan IA acotado.

Las recomendaciones devuelven propuesta, no aprobación ni readiness. Los candidatos incompatibles se excluyen antes de puntuar. Datos obligatorios desconocidos, evidencia insuficiente, empates o cobertura materialmente distinta impiden una recomendación confirmada. El resultado no se persiste automáticamente.

## Catálogos, procedencia y ejemplos

El catálogo técnico versionado contiene 23 candidatos y 96 registros de evidencia; SHA-256 tras R1 `d821931f513effe94c82f149226a8c655f18c6ec7bfbeb585f9c21d02d7c051d`. Los tres hechos de licencia conocidos se enlazan ahora a evidencia canónica con dimensión, sujeto y ámbito explícitos. El catálogo de tarifas CI/CD conserva SHA-256 `4e60ca3b5413c4889caa4bf10e7022adc61786cbcda509f6aa426f1ad8fc9217`. Los desconocidos se representan explícitamente. Las fuentes externas de starters fueron páginas/repositorios oficiales con revisión fechada y pins de commit cuando estaban disponibles. No se clonó, descargó, instaló ni ejecutó código de terceros. Licencias, seguridad, compatibilidad y costos sin evidencia suficiente permanecen `UNKNOWN` y no pasan a selección confirmada. Los detalles, fuentes, limitaciones y fórmulas se documentan en [asesores y gobernanza de costos](../architecture/advisors-and-cost-governance.md).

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
| Suite completa | `.venv/bin/python -m unittest discover -s tests -q` | 159 pruebas; 159 aprobadas, 0 fallidas, 0 omitidas; incluye las 144 previas y 15 regresiones R1 |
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
