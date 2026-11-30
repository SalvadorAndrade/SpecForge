# SpecForge

> **Una base reutilizable para iniciar proyectos y mantener su contexto, evidencia y ejecución bajo control.**
>
> Framework local-first, guiado por especificaciones y compatible con distintos stacks, destinos y agentes de desarrollo.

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

El plan es una propuesta verificable, no una autorización. `Bootstrap Apply` requiere aprobación declarativa ligada al plan y permisos locales efectivos. Las operaciones fuera del alcance aprobado quedan pendientes o bloqueadas.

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
| `specforge readiness evaluate --gate G0 --profile PROFILE.json --discovery BRIEF.json --json` | Evaluar readiness para un gate. |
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

La sintaxis exacta y los contratos están en [operaciones del Context Engine](docs/operations/context-engine.md), la [guía de Bootstrap](docs/operations/bootstrap-guide.md) y las referencias de arquitectura. Un checkpoint o handoff transmite contexto; no concede permisos. Para instalar el CLI desde la release privada v0.1.0, consulta la [guía de instalación](docs/installation.md) y las [notas de release](docs/releases/v0.1.0.md).

## Inicio rápido

Requisitos: Git y Python 3.12 o posterior. El repositorio es privado; accede con una cuenta autorizada.

```sh
git clone https://github.com/SalvadorAndrade/SpecForge.git
cd SpecForge
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m pip install --no-build-isolation --no-deps -e .
.venv/bin/specforge --version
.venv/bin/specforge context status --json
.venv/bin/specforge bootstrap catalog validate --json
```

Para preparar un proyecto, comienza con Discovery y revisa el perfil antes de generar un plan. Aplica únicamente después de validar el plan y preparar aprobación específica para ese proyecto y destino. La [guía de Bootstrap](docs/operations/bootstrap-guide.md) describe el flujo y sus límites.

## Instalación de la release privada

SpecForge Core v0.1.0 es una release privada y acotada, distribuida desde GitHub para cuentas autorizadas en la [página de release](https://github.com/SalvadorAndrade/SpecForge/releases/tag/v0.1.0). El wheel declara `jsonschema==4.26.0`; no incluye dependencias dentro del archivo. Revisa los hashes y sigue la [guía de instalación](docs/installation.md). La release no autoriza a instalar dependencias de proyectos generados ni a ejecutar infraestructura.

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

SpecForge Core v0.1.0 es la primera release **privada, pre-alpha y acotada**. Sprint 007 quedó cerrado administrativamente tras el PR #8. El Product Owner reporta que el arquitecto aceptó H007-01..10 y CA-007-01..11 al 95% antes del merge; la evidencia post-merge de CA-007-12 está verificada por el implementador y se presenta para confirmación independiente final. Esta release no equivale a readiness general: la readiness global de implementación sigue bloqueada y el progreso global `UNKNOWN` sin baseline aprobado. No se declara G3, G4 ni G5 `READY`. Consulta las [notas de release](docs/releases/v0.1.0.md) para las limitaciones. Numera MX no se ha inicializado y requiere autorización separada.

## Creado por

**Salvador Martínez Andrade**

SpecForge nació para evitar repetir la preparación y configuración de cada proyecto, conservar continuidad entre sesiones y agentes, mejorar la gobernanza y trazabilidad, y ofrecer una base reutilizable para productos reales.

## Repositorio y licencia

Este repositorio de GitHub es **privado**. No contiene una licencia pública raíz; no asumas permiso para redistribuir el código o los materiales. Algunas dependencias y starters externos tienen licencias propias y su atribución se conserva en sus respectivos proyectos.

---
