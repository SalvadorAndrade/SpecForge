# SpecForge

> [English version](README.en.md)
>
> **Specify. Build. Verify. Continue.**
>
> *Spec-driven engineering for human and AI collaboration.*
>
> Framework local-first, guiado por especificaciones y compatible con distintos stacks, destinos y agentes de desarrollo.

![SpecForge social preview](assets/brand/specforge-social-preview.jpg)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![v0.1.0 pre-alpha](https://img.shields.io/badge/release-v0.1.0%20pre--alpha-orange)](https://github.com/SalvadorAndrade/SpecForge/releases/tag/v0.1.0)
[![MIT License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

SpecForge es un framework reutilizable para inicializar proyectos web y relacionados. Ayuda a convertir una idea en un proyecto preparado para trabajar: reúne Discovery, manifiesto, readiness, bootstrap explícito, continuidad entre sesiones y gobernanza del trabajo. Está pensado especialmente para equipos que desarrollan de forma iterativa con agentes de programación basados en IA.

## Por qué existe

Cada proyecto vuelve a necesitar decisiones, estructura, documentación, controles y acuerdos de trabajo. Repetir esa preparación consume tiempo; reconstruir después lo decidido consume aún más.

SpecForge se creó para iniciar proyectos más rápido, reducir la configuración repetida, conservar continuidad entre sesiones y agentes, y hacer trazables las decisiones y la evidencia. Su intención es servir como una base reutilizable para proyectos reales, por ejemplo Numera MX, sin que eso implique que Numera MX ya se haya inicializado.

## Para quién

- Personas que construyen productos por su cuenta.
- Product managers técnicos y arquitectos.
- Equipos pequeños que necesitan un proceso repetible.
- Desarrolladores que trabajan con Codex, Claude Code u otros agentes.
- Personas que quieren una base de proyecto gobernada en vez de volver a empezar desde cero.

## Capacidades principales

| Capacidad | Qué aporta |
|---|---|
| Discovery y Project Manifest | Registra propósito, alcance, restricciones, contexto y decisiones del proyecto. |
| Readiness | Evalúa gates y explica faltantes antes de avanzar; `READY` no concede permisos. |
| Aprobaciones reutilizables | Verifica firmas OpenSSH sobre alcance material de sprint; v1 conserva su estado declarativo sin autenticidad elevada. |
| Evidencia de permisos | Observa permisos locales o datos disponibles de GitHub sin escribir, conceder ACL ni ejecutar la operación. |
| Bootstrap | Prepara un plan reproducible y, con aprobación explícita, materializa perfiles locales o importa un starter revisado. |
| Especificaciones y sprints | Relaciona requisitos, criterios, tareas, validaciones y evidencia; conserva transiciones e historial. |
| Asesores y gobernanza | Compara stacks y opciones de despliegue; estima costos CI/CD e IA con incertidumbre visible. |
| Skills y adaptadores | Describe capacidades de agentes y ofrece instrucciones reutilizables sin acoplar el Core a un proveedor. |
| Continuidad | Persiste checkpoints y handoffs verificables mediante Git y Context Engine. |

SpecForge es local-first, stack-agnostic, deployment-agnostic y agent-agnostic. JSON versionado es el formato estructurado canónico; Git y el filesystem local son la persistencia. El bootstrap no despliega, activa MCP ni ejecuta automáticamente el código importado.

## Cómo funciona

```mermaid
flowchart TD
    A[Idea del proyecto] --> B[Discovery]
    B --> C[Project Manifest]
    C --> D[Readiness Gates]
    D --> E[Bootstrap Plan]
    E --> F[Approval]
    F --> G[Bootstrap Apply]
    G --> H[Proyecto generado]
    H --> I[Checkpoint y Handoff]
    I --> J[Trabajo por sprints]
```

El plan es una propuesta verificable, no una autorización. `Bootstrap Apply` conserva su control local y scope explícito. Para gates G1/G2, una autorización v2 solo se considera verificada con firma, política de confianza protegida y solicitud exacta; v1 continúa en revisión cuando se requiere autenticidad. Los gates nunca ejecutan la operación ni conceden permisos.

## Aprobaciones y resolución de gates

Un Product Owner puede firmar una vez un scope material de sprint/tareas y reutilizarlo en todas las actividades rutinarias cubiertas. La aprobación del sprint autoriza ese conjunto acotado; no se repite por cada tarea. El digest incluye proyecto, repositorio, ejecutor, operaciones, destino, presupuesto y restricciones; no fija un HEAD inmutable, por lo que los commits rutinarios no invalidan el scope. Un cambio material requiere una aprobación nueva. Merge, release, producción, acciones destructivas, aceptación de riesgos de seguridad y gasto requieren autorización fresca de una sola operación.

La verificación usa OpenSSH `ssh-keygen -Y sign/verify`, sin criptografía propia ni dependencia Python nueva. La clave privada queda con su propietario; claves públicas y política de confianza deben estar fuera del repositorio y fuera de la escritura del proceso/agente. En esta versión, la identidad local observada es `uid:<n>` y no distingue sesiones de agente. La identidad GitHub puede consultarse con `gh`, pero rol general, token scopes y reglas de rama no siempre permiten determinar el permiso efectivo; en esos casos se conserva `NEEDS_REVIEW`.

`READY` describe gates satisfechos para el contexto evaluado. No autentica por sí solo, no modifica permisos y no ejecuta comandos. Las aprobaciones v1 siguen siendo legibles, pero no se reinterpretan como autenticadas.

La configuración de confianza y sus requisitos se explican en la [guía de setup de aprobación](docs/operations/approval-trust-setup.md); el estado y límites de la implementación están en [readiness Sprint 008](docs/operations/readiness-sprint-008.md) y en el [diseño del ciclo de aprobación](docs/architecture/approval-lifecycle-design.md). G2 local observa permiso únicamente sobre la raíz del proyecto (`.`); una ruta distinta no satisface el gate.

## Metodología

SpecForge combina:

1. **Spec-Driven Development:** requisitos, especificaciones y criterios de aceptación explícitos.
2. **Ejecución por sprints:** tareas acotadas, dependencias, evidencias y revisiones.
3. **Decisiones de arquitectura (ADR):** las decisiones aprobadas conservan identidad y trazabilidad.
4. **Readiness gates:** comprobaciones progresivas antes de decisiones de implementación o cierre.
5. **CACCP:** protocolo de recuperación de contexto entre sesiones, conversaciones y agentes.
6. **Checkpoints y handoffs:** registro verificable de estado, restricciones, evidencia y siguiente acción.
7. **Feature freeze:** control del alcance mientras se revisa y cierra una entrega.

Los porcentajes de progreso no sustituyen la evidencia ni la aceptación independiente. Una recomendación tampoco equivale a aprobación o permiso.

## Token Efficiency & Cost-Aware AI Development

La eficiencia de tokens es un principio de diseño de SpecForge: conservar el contexto útil en artefactos versionados y recuperar solo lo que requiere la actividad actual. El objetivo es evitar reconstrucciones y transferencias repetidas de conversaciones completas; no prometer un porcentaje de ahorro.

```mermaid
flowchart LR
    U[Propietario define alcance] --> P[Agente de planificación]
    P -->|specs, ADR, restricciones| G[(Git: fuente canónica)]
    G --> A[Agente de arquitectura/revisión]
    A -->|decisiones y dictamen| G
    G --> I[Agente implementador]
    I -->|cambios y evidencia| G
    G --> R[Agente receptor recupera contexto selectivo]
    R -->|siguiente tarea autorizada| U
```

| Flujo conversacional tradicional | Flujo con SpecForge |
|---|---|
| Copiar transcripciones largas para volver a explicar el proyecto. | Recuperar checkpoint, handoff, decisiones y referencias desde Git. |
| Mantener criterios y restricciones dispersos en mensajes. | Reutilizar specs, ADR, alcance y evidencia canónicos. |
| Repetir investigaciones sin comprobar qué ya fue verificado. | Consultar la procedencia, vigencia y resultado registrado antes de repetir trabajo. |
| Cada agente reconstruye el estado según su conversación. | Cada agente recibe el contexto pertinente y verifica rama, HEAD, artefactos y bloqueos. |
| El traspaso puede mezclar estrategia, ejecución y permisos. | Separar razonamiento estratégico, implementación y aprobación humana. |

### Cómo se reutiliza el contexto

- Para **planificar**, se consultan propósito, requisitos, decisiones y restricciones del proyecto.
- Para **implementar una tarea**, se recuperan el sprint, la tarea, sus dependencias, criterios, archivos y límites relevantes.
- Para **revisar**, se consultan cambios, resultados, procedencia y evidencia vinculada, sin trasladar toda la conversación de implementación.
- Para **reanudar otra sesión**, CACCP verifica identidad del repositorio, rama, HEAD, checkpoint, referencias y handoff. Si algo cambió o falta, el estado queda visible para revisión.

Context Engineering, Context Persistence, Selective Context Retrieval, Context Reuse, Cross-Agent Context Continuity y Evidence-Driven Execution describen mecanismos y prácticas existentes del Core. Los adaptadores son agent-agnostic en su arquitectura; la validación empírica de Claude Code sigue diferida y no se afirma paridad entre proveedores.

Los beneficios esperados son menos reconstrucción repetitiva, menos transferencia redundante, mejor reutilización de cuotas disponibles y menor fricción al cambiar de agente. Son objetivos cualitativos, no resultados financieros medidos. El enfoque también se describe como **Cost-Aware AI Orchestration**, pero la planificación y el reparto de trabajo siguen siendo explícitos y revisables.

**Conceptos de diseño:** Token Efficiency · Context Engineering · Context Persistence · Selective Context Retrieval · Cross-Agent Context Continuity · Cost-Aware AI Orchestration · Agent-Agnostic Development · Context Reuse · Evidence-Driven Execution · Separation of Reasoning and Execution.

### Cuotas individuales y costo total

La reducción de contexto redundante puede ayudar a evitar consumo innecesario dentro de la cuota de un agente. Distribuir el trabajo entre varios agentes, modelos o sesiones puede, a la vez, aumentar el consumo total. El resultado depende de la tarea, el proveedor y el uso observado: SpecForge no publica benchmarks ni porcentajes de ahorro, no mide tokens que el host no expone y no garantiza ahorro financiero.

AI Resource Governance permite registrar límites, presupuestos y datos desconocidos para planes revisables. **No existe un enrutador automático de modelos, un optimizador automático de tokens ni un sistema de facturación.** La selección de agente/modelo, la asignación y la ejecución siguen sujetas a decisiones y autorizaciones explícitas.

## Caso práctico: MCP SQL Server

El flujo reportado para el repositorio público [MCP SQL Server](https://github.com/SalvadorAndrade/mcp-sqlserver) muestra la separación entre razonamiento y ejecución:

1. ChatGPT participa como arquitecto y revisor.
2. Codex implementa tareas autorizadas.
3. SpecForge conserva decisiones, checkpoints, handoffs y evidencia en artefactos del proyecto.
4. GitHub conserva esos artefactos versionados.
5. ChatGPT recupera el estado desde el repositorio, en vez de recibir una transcripción completa copiada por el propietario.

Los roles se configuran por proyecto; esta distribución es un ejemplo, no una asignación fija. La secuencia se documenta como experiencia reportada del caso. En esta preparación también se ejecutaron restore y context-audit localmente sobre el snapshot público completo y ambos devolvieron `READY`; eso no es una prueba independiente de una nueva conversación de ChatGPT. La evidencia pública registra una ejecución de integración en GitHub Actions para SQL Server 2022, con cuatro herramientas ejecutadas y 20 registradas. No demuestra ejecución individual de las otras 16, compatibilidad de Docker SQL Server en macOS ARM64 ni ausencia de límites en producción. El presupuesto USD 0 es el valor reportado en sus documentos.

Claude y Claude Code, así como otros agentes compatibles, pueden ocupar roles configurados cuando estén disponibles y autorizados. La validación empírica de Claude Code está diferida; no se presenta como probada.

El [caso de portafolio MCP SQL Server](docs/showcase/mcp-sqlserver.md) reúne fuentes, resultados y límites observados. La [revisión de preparación pública](docs/operations/public-readiness-audit.md) conserva el estado histórico de la auditoría y los hallazgos que siguen abiertos tras la autorización de distribución.

## Proyectos y validación observada

| Tipo o flujo | Alcance demostrado | Límite importante |
|---|---|---|
| React + Vite + TypeScript | Perfil generado; dependencias instaladas con lockfile, typecheck, build de producción, preview local y comprobación inicial en navegador. | Validación acotada al fixture y a las versiones registradas en la evidencia de Sprint 007. |
| Automatización Python / CLI | Perfil generado; CLI y pruebas locales con datos sintéticos, sin servicios obligatorios. | No implica que una aplicación de otro proyecto haya sido inicializada. |
| Starter SaaS con `PROJECT_ROOT` | Se importó el starter `mickasmt/next-saas-stripe-starter` en su revisión fijada; typecheck, build, inicio local y rutas públicas comprobados. | Autenticación, base de datos, billing y pagos no se verificaron. No es una recomendación universal de starter. |
| Estrategia `ARCHIVE` | Conserva una fuente externa revisada bajo `.specforge/upstream/` para inspección acotada. | Archivar no integra la aplicación en la raíz ni certifica que funcione. Un fixture histórico Saasy tuvo un fallo de build en backend. |
| Inicialización con agentes | Core incluye adaptadores y skills; se observó el descubrimiento nativo de una skill en Codex. | Claude Code no estuvo disponible para prueba empírica; no se afirma paridad entre proveedores ni activación de skills. |

Los resultados detallados, revisiones de origen y limitaciones están en [evidencia de entrega de Sprint 007](docs/operations/sprint-007-delivery-evidence.md), [evidencia R6](docs/operations/sprint-007-r6-h007-10-evidence.md) y la [investigación de catálogo](docs/research/sprint-007-catalog-research.md).

## Comandos principales

El CLI es local. Los comandos de inspección y planificación no escriben proyectos; `apply` es una operación local separada que requiere una aprobación válida.

| Comando | Uso |
|---|---|
| `specforge --version` | Ver la versión instalada. |
| `specforge discover --input BRIEF.json --json` | Validar Discovery y mostrar datos faltantes. |
| `specforge manifest validate --input MANIFEST.json --json` | Validar el Project Manifest canónico. |
| `specforge readiness evaluate --gate G0 --profile PROFILE.json --discovery BRIEF.json --json` | Evaluar readiness para un gate. G1/G2 aceptan `--trust-policy`, `--approval-request` y `--permission-request` para evidencia actual. |
| `specforge approval digest --input APPROVAL-v2.json --json` | Calcular el digest material para un scope reutilizable, sin escribir archivos. |
| `specforge approval verify --input .specforge/approvals/sprint.json --request REQUEST.json --trust-policy /ruta/protegida/trust.json --json` | Verificar firma, principal, delegación, alcance, vigencia y revocación. Sin política protegida devuelve `NEEDS_REVIEW`. |
| `specforge permission inspect --input PERMISSION-REQUEST.json --json` | Inspeccionar permisos locales o GitHub en modo de solo lectura. |
| `specforge bootstrap catalog validate --json` | Validar catálogos locales de Bootstrap. |
| `specforge init --json` | Preparar interactivamente un perfil y plan de Bootstrap. |
| `specforge bootstrap plan --input PROFILE.json --json` | Generar un plan de solo lectura. |
| `specforge bootstrap validate --input PLAN.json --json` | Revalidar un plan y sus entradas. |
| `specforge bootstrap apply --input PLAN.json --approval APPROVAL.json --json` | Aplicar localmente un plan aprobado. |
| `specforge spec validate --input RECORDS.json --json` | Validar requisitos, especificaciones y criterios. |
| `specforge trace audit --input BUNDLE.json --json` | Auditar relaciones y cobertura de trazabilidad. |
| `specforge sprint status --input BUNDLE.json --json` | Consultar estado derivado de un sprint. |
| `specforge sprint next --input BUNDLE.json --json` | Identificar la siguiente tarea disponible sin ejecutarla. |
| `specforge progress --input BUNDLE.json --json` | Calcular progreso reportado, verificado y aceptado. |
| `specforge skills list --json` | Consultar el registro local de skills. |
| `specforge agent doctor --agent codex --json` | Inspeccionar capacidades observables sin iniciar una sesión. |
| `specforge context status --json` | Ver la rama, Git y el checkpoint actual. |
| `specforge restore --json` | Recuperar el informe de contexto actual en modo de solo lectura. |
| `specforge context-audit --json` | Auditar integridad, referencias, historial y estado del checkpoint. |
| `specforge checkpoint --input SEED.json --json` | Persistir un checkpoint local explícito. |
| `specforge handoff create --input SEED.json --json` | Crear un handoff neutral ligado a un checkpoint. |

La sintaxis exacta y los contratos están en [operaciones del Context Engine](docs/operations/context-engine.md), la [guía de Bootstrap](docs/operations/bootstrap-guide.md) y las referencias de arquitectura. Un checkpoint o handoff transmite contexto; no concede permisos. Para instalar el CLI, consulta la [guía de instalación](docs/installation.md) y las [notas históricas de v0.1.0](docs/releases/v0.1.0.md). La licencia vigente del código propio en la rama actual no modifica retroactivamente el tag ni los artefactos de esa release.

## Inicio rápido

Requisitos: Git y Python 3.12 o posterior. El repositorio es público. La release v0.1.0 y su tag son artefactos históricos que no se han reconstruido ni modificado en este cambio.

```sh
git clone https://github.com/SalvadorAndrade/SpecForge.git
cd SpecForge
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m pip install --no-build-isolation --no-deps .
.venv/bin/specforge --version
.venv/bin/specforge context status --json
.venv/bin/specforge bootstrap catalog validate --json
```

Para preparar un proyecto, comienza con Discovery y revisa el perfil antes de generar un plan. Aplica únicamente después de validar el plan y preparar aprobación específica para ese proyecto y destino. La [guía de Bootstrap](docs/operations/bootstrap-guide.md) describe el flujo y sus límites.

## Instalación

La guía de instalación explica cómo preparar un entorno virtual e instalar el CLI desde el repositorio y cómo verificar la versión. La release `v0.1.0` es un artefacto pre-alpha histórico: su tag y archivos no se reconstruyen ni modifican por la decisión DC-045. El wheel declara `jsonschema==4.26.0`; no incluye esa dependencia dentro del archivo. La licencia MIT incorporada en esta rama aplica al código propio de SpecForge en el alcance documentado en [LICENSE](LICENSE) y [avisos de terceros](THIRD_PARTY_NOTICES.md).

## Arquitectura

El Core conserva los contratos y reglas compartidas; los motores especializados los reutilizan. Los adaptadores de agentes traducen capacidades e instrucciones sin reemplazar la lógica canónica.

```mermaid
flowchart LR
    A[SpecForge Core] --> B[Bootstrap Engine]
    A --> C[Context Engine]
    A --> D[Discovery y Readiness]
    A --> E[Starter Registry]
    A --> F[UI/UX Registry]
    A --> G[Feature Registry]
    A --> H[Skills y Agent Adapters]
```

El repositorio contiene contratos, catálogos versionados, esquemas JSON, plantillas y documentación operativa. La arquitectura evita convertir un candidato de catálogo en una dependencia, selección, aprobación o permiso implícitos.

Consulta los [diagramas de arquitectura y operación](docs/showcase/diagrams.md) para ver los flujos detallados.

## Continuidad entre agentes y CACCP

[CACCP](context/protocols/continuity.md) es el protocolo canónico para recuperar y transferir contexto. Comprueba repositorio, rama, HEAD, checkpoint, hashes de referencias, estado del árbol y handoff antes de continuar.

```mermaid
sequenceDiagram
    participant U as Usuario
    participant A as Agente actual
    participant R as Repositorio
    participant B as Otro agente
    U->>A: Solicita trabajo
    A->>R: Lee checkpoint y handoff
    A->>R: Actualiza evidencia y contexto
    B->>R: Recupera contexto
    B->>U: Continúa el trabajo
```

Git y los artefactos versionados son la fuente de verdad. Los handoffs no trasladan memoria privada de una conversación ni dan permiso para realizar operaciones. Para reglas, estados y recuperación, consulta el [protocolo CACCP](context/protocols/continuity.md) y [Context Engine](docs/operations/context-engine.md).

## Ejemplos de uso

- Preparar una automatización local que procesa archivos y conserva su trabajo sin depender de cloud.
- Evaluar una base SaaS y sus componentes antes de aceptar servicios o costos.
- Generar una aplicación React y gestionar sus dependencias fuera del proceso de Bootstrap.
- Continuar una implementación por sprints y recuperar sus decisiones en otra sesión.
- Preparar una futura base repetible para proyectos como Numera MX; la inicialización real de Numera MX no se ha realizado.

## Estado actual

SpecForge Core v0.1.0 es la primera release **pre-alpha y acotada**; el repositorio es público bajo la autorización posterior DC-045 para el código propio. Sprint 007 quedó cerrado administrativamente tras el PR #8, con sus limitaciones históricas documentadas. El Product Owner autorizó Sprint 008 para Approval Lifecycle & Gate Resolution; está activo en su rama de implementación y sus criterios aún esperan revisión arquitectónica independiente. La implementación global permanece bloqueada y el progreso global es `UNKNOWN` sin baseline aprobado. G4/G5 no están implementados. Consulta las [notas de release](docs/releases/v0.1.0.md) y la [evidencia de Sprint 008](docs/operations/sprint-008-implementation-evidence.md) para el alcance y limitaciones. Numera MX no se ha inicializado y requiere autorización separada.

## Creado por

**Salvador Martínez Andrade**

SpecForge nació para evitar repetir la preparación y configuración de cada proyecto, conservar continuidad entre sesiones y agentes, mejorar la gobernanza y trazabilidad, y ofrecer una base reutilizable para productos reales.

## Repositorio y licencia

El repositorio de GitHub es **público**. El código original propio de SpecForge se distribuye bajo MIT conforme a DC-045 y al archivo [LICENSE](LICENSE). La licencia no se extiende a materiales, dependencias, starters, documentación, skills o assets de terceros; conserva sus licencias y avisos. La auditoría histórica mantiene hallazgos y limitaciones pendientes, descritos en el [informe de preparación pública](docs/operations/public-readiness-audit.md).

---
