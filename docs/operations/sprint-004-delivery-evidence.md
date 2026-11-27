# Sprint 004 — Delivery Evidence

## Estado y alcance

La rama autorizada `feature/sprint-004-advisors-cost-governance`, basada en `main` `7feaf3224172603ab931a03fe0e62187d6e98016`, fue squash-merged con autorización explícita del Product Owner mediante el [PR #5 integrado](https://github.com/SalvadorAndrade/SpecForge/pull/5). Merge commit: `47de961f034197e91595b2b67491979d80b3185a`. Sprint 004 está **CLOSED**; su aceptación final es 100% tras CA-004-10. El arquitecto aceptó H004-01..H004-07 y CA-004-01..09 con 95% ponderado antes del merge. Los hashes e identificadores definitivos de continuidad están en el comentario de cierre de PR #5. `framework.yaml` mantiene `implementation: blocked`; Sprint 005 continúa `not_started` y no fue planificado ni iniciado.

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
| S004-10 — Docs, CLI y continuidad | 5% | CLI, documentación, fixtures y wheel verificado; continuidad sintética y recuperación desde `main` después del squash | Completa y aceptada tras restore/audit/handoff `READY`/`READY`/`VALID` en `main` |

## Matriz de aceptación CA-004

El arquitecto aceptó CA-004-01..09 con 95% ponderado antes del merge. CA-004-10 se aceptó tras la recuperación post-merge de `main` descrita abajo, llevando la aceptación final a **100%**. El implementador registra el dictamen; no lo emite ni lo autocertifica.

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
| CA-004-10 | CLI/documentación previas conservadas; enlaces y continuidad R1 verificados con Context Engine tras publicar, incluido el ciclo squash | Aceptado después de continuidad post-merge; finalización ponderada 100% |

### Dictamen arquitectónico y autorización de cierre (pre-merge)

El Product Owner comunicó el dictamen de segunda revisión independiente sobre el HEAD `34feb74269bc5cadd8c27cf8f255bb706f76afe4`: H004-01..H004-07 y CA-004-01..CA-004-09 aceptados; aceptación ponderada **95%**. CA-004-10 permanece condicionada a validar continuidad y cierre. La revisión arquitectónica fue estática y de solo lectura. El arquitecto no ejecutó independientemente las 159 pruebas ni recalculó los hashes del checkpoint de R1; esos resultados se registran por separado como verificados/ejecutados por el implementador durante este preflight.

El Product Owner autorizó expresamente el cierre y squash merge de PR #5 sujeto a todas las validaciones finales. Esta autorización se aplica solo a Sprint 004 y no autoriza planificar ni implementar Sprint 005. En el punto pre-merge, el sprint aún estaba activo y la aceptación final era 95%, no 100%.

### Validaciones finales pre-merge ejecutadas por el implementador

Se verificó el código sin cambios funcionales posteriores al HEAD auditado `34feb74269bc5cadd8c27cf8f255bb706f76afe4`. En ese HEAD se ejecutó `.venv/bin/python -m unittest discover -s tests -q`: **159 pruebas, 159 aprobadas, 0 fallidas, 0 omitidas (46.305 s)**; `.venv/bin/python -m compileall -q src tests` pasó. Además, en el checkout limpio: 13 esquemas pasaron meta-validación Draft 2020-12; 10 fixtures positivos de asesores, CI/CD, IA, Discovery, Manifest y Context pasaron validación estructural/de formato; los comandos CLI de stack, deployment, CI/CD estimate/audit y AI plan produjeron los estados esperados, y la ayuda de starter/architecture se invocó correctamente. El checkpoint/handoff R1 vigente y sus siete referencias se recalcularon y coincidieron; restore/audit/handoff fueron READY/READY/VALID. Después de los cambios documentales pre-merge, `git diff --check` pasó, 205 enlaces Markdown relativos en 81 documentos resolvieron y el escaneo de 65 rutas cambiadas no encontró secretos, credenciales, claves privadas ni rutas personales.

### Reproducción sintética del ciclo squash

En un repositorio temporal independiente se creó `main`, después `feature/squash-continuity`, luego un commit exclusivo de feature `90d3b4f3e13567cead7078050850845fae96bbc3`, y **después** el checkpoint y el handoff. Tras persistir ambos artefactos en `d19b91583f6c6870d576f570938b48428ba6e6f3`, restore/audit/handoff dieron `READY`/`READY`/`VALID`. El squash creó synthetic main `64716018ec5906c85ffa9cc53b0b37d9fa5abf67`; `git merge-base --is-ancestor` confirmó que el `context_commit` original no es ancestro. El contexto previo dio `STALE` en restore y audit con `COMMIT_NOT_ANCESTOR` (también se identificó el cambio de rama del contexto/handoff).

Los bytes históricos permanecieron idénticos: SHA-256 del checkpoint `0aefbe73259c5f5e6beefdabf04278b2ad08e727d48685d0aba148dbf16c82b5`; SHA-256 del handoff `0a2c9412073c0fa57b5101389999646561bd5c55cb47af11270e15993e024300`. Desde synthetic main se generó y persistió checkpoint `chk-ace55d9c3d73` y handoff `hof-029fc6878277`; restore/audit/handoff recuperaron `READY`/`READY`/`VALID`, con `permission_grant: false` y `allowed_operations: []`. El synthetic main final fue `f4361007d10312e95d623b8c17e05c7c0e89985c`. El código de Context Engine no fue modificado para esta prueba y ningún artefacto sintético se incorporó al repositorio real.

### Continuidad post-merge en el repositorio real

El squash merge incorporó el checkpoint pre-merge `chk-ec5ebfd9fb8b` (SHA-256 `65aea0ec8d5acb1efc1493d39825378663a11643ac47c50185e1f8cb0dd81f2c`) cuyo `context_commit` era `e2a71638790b562e439e48b8f2d5e5a3ac3a3272`. En `main` el commit feature ya no es ancestro, por lo que restore/context-audit reportaron el esperado `STALE` con `COMMIT_NOT_ANCESTOR`; también se identificó `BRANCH_CHANGED`. El handoff de feature devolvió `BLOCKED` por diferencia de rama. Los artefactos históricos no fueron editados.

Desde `main` se creó el checkpoint de recuperación `chk-eb25d25bead2` (SHA-256 `2af042d77146adfe5bc14318c9238d54bb82c5c034e40649b48b2843feb13784`) y el handoff `hof-c1833d24985b` (integridad SHA-256 `7e980e1b161fa5031696b4de934c6d1ddd742764d8e7d42e64595472af451ea9`). Tras publicar ambos, restore fue `READY`, context-audit `READY`, handoff `VALID`, `permission_grant: false`, puntero y hashes correctos, árbol limpio. Esta recuperación satisfizo CA-004-10 antes de actualizar el estado canónico a cerrado. El checkpoint/handoff definitivos, generados después de consolidar estos documentos, y su verificación posterior están registrados en el comentario de cierre de PR #5.

Después de actualizar los documentos canónicos de cierre, `git diff --check` pasó; 205 enlaces relativos en 81 documentos Markdown resolvieron; un escaneo de 69 rutas cambiadas no encontró secretos, credenciales, claves privadas ni rutas personales. No se repitió la suite tras el merge porque los cambios posteriores al preflight fueron solo documentales y de Context Engine; no hubo cambios funcionales al código auditado.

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
| Fixtures positivos | `FormatChecker` directo sobre asesores, CI/CD, AI, Discovery, Manifest y Context | 10 válidos; regresiones negativas/semánticas en suite completa |
| Catálogos | Validación semántica de candidato; hashes SHA-256 listados arriba | 23 candidatos y 96 evidencias; catálogo de tarifas versionado y fechado |
| CLI | En la validación de implementación se reportaron los siete comandos; en preflight se reejecutaron stack, deployment, CI/CD estimate/audit, AI plan y la ayuda de starter/architecture | Estados esperados (`RECOMMENDED`, `NOT_APPLICABLE`, `NEEDS_REVIEW`); pruebas de error y compatibilidad en unittest |
| Empaquetado | Wheel setuptools, contenido y comparación byte a byte; ejecución fuera del checkout | Aprobado; 35 recursos; no se afirmó instalación limpia |
| Compatibilidad anterior | CLI, Context Engine, Manifest, Discovery y Readiness dentro de suite completa | Sin regresiones observadas |
| Enlaces Markdown relativos | Escaneo pre-merge de 81 documentos Markdown del repositorio | 205 referencias relativas; 0 rotas |
| Secretos/rutas personales | Escaneo pre-merge por claves privadas, tokens GitHub, credenciales, rutas de usuario y checkout | 65 rutas cambiadas; 0 coincidencias; verificación post-merge de documentos de cierre registrada abajo |
| `git diff --check` | Árbol completo pre-merge | Aprobado; verificación post-merge de documentos de cierre registrada abajo |
| Workflows, infraestructura y dependencias | Inspección de diff y `pyproject.toml` | Sin nuevos workflows, infraestructura ni dependencias |

El comentario de cierre de PR #5 conserva los SHA, checkpoint/handoff definitivos, sus hashes y la verificación posterior. La revisión independiente aceptó el alcance declarado; el arquitecto no ejecutó las 159 pruebas ni recalculó los hashes R1.

## Trazabilidad global y pendientes

Los estados globales se conservan sin ampliarlos por documentación o resultados sintéticos:

- **AC-001:** selección diferenciada parcialmente validada y Sprint 004 aceptado para el alcance evaluador; inicialización real y comparación contra manifiestos en repositorios independientes quedan pendientes de Sprint 007.
- **AC-002:** recuperación entre conversaciones distintas de ChatGPT sigue pendiente.
- **AC-003:** paridad empírica Codex/Claude sigue pendiente de Sprint 006.
- **AC-004:** aceptado para el alcance Discovery y G0/G1/G2 de Sprint 003; no se extiende a gates futuros.
- **AC-007:** evaluación/auditoría local aceptada para el alcance Core de Sprint 004; entitlement real, facturación de cuentas y enforcement externo no demostrados.
- **AC-008:** conservar la evidencia previa de continuidad; esta entrega no demuestra recuperación entre conversaciones ChatGPT.

Pendientes posteriores: revalidación de snapshots volátiles antes de decisiones reales; evidencia de entitlement/consumo si se evalúa CI remoto; seguridad/licencia/compatibilidad aún desconocidas para algunos componentes; recuperación entre conversaciones ChatGPT (AC-002); paridad empírica Codex/Claude en Sprint 006 (AC-003); instalación limpia en Sprint 007. No se planifica ni inicia Sprint 005.

## Fuera de alcance / efectos

El único cambio de código fue el contenido aprobado de PR #5; el cierre post-merge solo actualiza documentos y Context Engine. No se inició Sprint 005. No se crearon workflows, infraestructura, servicios, bases de datos, APIs, MCP, hooks ni dependencias nuevas; no se publicaron paquetes; no se conectaron cuentas de proveedores; no se instaló ni ejecutó starter externo; no se invirtió gasto adicional.
