# Diagramas de SpecForge / SpecForge diagrams

Diagramas conceptuales de los flujos implementados en Core. Un gate, resultado o artefacto no concede permiso por sí mismo. Los rótulos conservan nombres canónicos de módulos y estados para que la referencia sirva en ambas versiones del README.

## 1. Arquitectura Core / Core architecture

```mermaid
flowchart LR
    U[Propietario y equipo] --> C[SpecForge Core]
    C --> D[Discovery y Manifest]
    C --> R[Readiness]
    C --> B[Bootstrap Engine]
    C --> S[Spec y Sprint Engines]
    C --> A[Advisors y Governance]
    C --> X[Skills y Agent Adapters]
    C --> K[Context Engine]
    D --> G[(Git y filesystem del proyecto)]
    R --> G
    B --> G
    S --> G
    A --> G
    X --> G
    K --> G
```

## 2. Discovery y Project Manifest

```mermaid
flowchart TD
    P[Objetivo, usuarios y restricciones] --> D[Discovery brief]
    D --> V{Validación de contrato}
    V -->|Faltantes o contradicciones| Q[Preguntas y revisión del propietario]
    Q --> D
    V -->|Consistente para el alcance| M[Project Manifest versionado]
    ADR[Decisiones y aprobaciones aplicables] --> M
    M --> G[(Repositorio del proyecto)]
```

## 3. Readiness gates

```mermaid
flowchart LR
    G0[G0 Discovery] --> G1[G1 alcance y aprobación]
    G1 --> G2[G2 especificación y evidencia]
    G2 --> G3P[G3 pre-close]
    G3P --> G3F[G3 final-close]
    G3F --> C[Cierre autorizado por separado]
    G2 -. no implementado .-> G4[G4 BLOCKED]
    G4 -. no implementado .-> G5[G5 BLOCKED]
    X[UNKNOWN o bloqueo] --> N[Corregir, revisar o detener]
    G0 --> X
    G1 --> X
    G2 --> X
    G3P --> X
    G3F --> X
```

## 4. Bootstrap Plan, aprobación y Apply

```mermaid
flowchart TD
    I[Discovery, Manifest, perfil y fuentes fijadas] --> P[Bootstrap Plan de solo lectura]
    P --> V[Validar digest, entradas, inventario y destino]
    V --> R[Revisión de plan y riesgos]
    R --> A[Aprobación declarativa ligada al plan]
    A --> C[Revalidar aprobación, fuentes y bundle]
    C -->|Válido y permisos locales efectivos| W[Bootstrap Apply local]
    C -->|Obsoleto, incompatible o no autorizado| B[Bloqueado; sin ampliar alcance]
    W --> O[Proyecto y evidencia de operación]
```

## 5. Sprint y ejecución gobernada

```mermaid
stateDiagram-v2
    [*] --> proposed
    proposed --> planned
    planned --> approved
    approved --> active
    active --> blocked
    blocked --> active
    active --> review
    review --> rejected
    rejected --> active
    review --> accepted
    accepted --> closed
    active --> cancelled
    approved --> cancelled
```

Las transiciones son declarativas y validadas contra alcance, dependencias, evidencia, aprobación y readiness aplicables. La tarea siguiente se puede recomendar; el motor no la ejecuta automáticamente.

## 6. Context Engine

```mermaid
flowchart LR
    G[(Git: rama, HEAD y árbol)] --> C[Checkpoint canónico]
    R[Referencias de evidencia] --> C
    C --> H[Hashes e identidad del contexto]
    H --> P[Puntero actual]
    P --> X[Restore y context-audit]
    C --> O[Handoff neutral]
    O --> X
    X -->|Vigente| N[Continuar con la siguiente actividad]
    X -->|Stale, divergente o incompleto| Q[NEEDS_REVIEW o BLOCKED]
```

## 7. CACCP: recuperación antes de continuar

```mermaid
flowchart TD
    S[Inicio de una sesión] --> I[Identificar repo, cuenta, rama y PR autorizados]
    I --> H[Leer checkpoint, referencias y handoff]
    H --> V[Verificar digest, hashes, ascendencia y working tree]
    V --> D{¿Coinciden con alcance y autorizaciones?}
    D -->|Sí| C[Recuperar objetivo, estado, límites y siguiente acción]
    D -->|No| R[Registrar discrepancia y detener operaciones dependientes]
    C --> W[Trabajar solo dentro del alcance aprobado]
```

## 8. Checkpoint y handoff

```mermaid
sequenceDiagram
    participant E as Evidencia canónica
    participant CE as Context Engine
    participant G as Git
    participant N as Nueva sesión
    E->>CE: Seed con refs, estado y restricciones
    CE->>CE: Validar schema, identidad y referencias
    CE->>G: Persistir checkpoint, hashes y puntero
    CE->>G: Crear handoff vinculado al checkpoint
    N->>G: Leer checkpoint y handoff
    N->>CE: Restore, audit y handoff validation
    CE-->>N: Contexto vigente o razones de revisión
    Note over CE,N: allowed_operations vacío; permission_grant false
```

## 9. Roles configurables: PO, arquitectura y agentes

```mermaid
flowchart LR
    PO[Product Owner: autoriza alcance] -->|decisión explícita| R[(Repositorio y registro canónico)]
    R --> P[Agente de planificación]
    P --> R
    R --> A[Arquitecto: revisión independiente]
    A -->|dictamen y límites| R
    R --> I[Agente implementador]
    I -->|cambios y pruebas| R
    R --> V[Verificador o agente receptor]
    V -->|revisión, no autoaceptación| R
    PO -->|acepta, rechaza o detiene| R
```

La asignación anterior ilustra separación de funciones; los roles y agentes se configuran por proyecto. Los registros de rol no autentican a una persona.

## 10. Advisors y gobernanza

```mermaid
flowchart LR
    N[Necesidades y restricciones] --> C[Catálogos versionados]
    E[Evidencia, licencia, compatibilidad y costos] --> C
    C --> A[Evaluación determinista]
    A --> O[Recomendación explicable y limitaciones]
    O --> H[Revisión y aprobación humana]
    H --> P[Plan sujeto a readiness y autorización]
    P --> X[Operación explícita si está autorizada]
    U[Desconocido o evidencia obsoleta] --> O
```

## 11. Trazabilidad REQ → REVIEW

```mermaid
flowchart LR
    REQ[REQ] --> SPEC[SPEC]
    SPEC --> AC[AC]
    AC --> TASK[TASK]
    TASK --> TEST[TEST o validación]
    TEST --> EVD[EVD con procedencia y hashes]
    EVD --> REVIEW[REVIEW independiente]
    REVIEW --> STATE[Estado efectivo y progreso derivado]
```

La cadena permite métodos automatizados, manuales, documentales, estáticos o funcionales según el criterio y el riesgo. La existencia de un archivo o una referencia no demuestra por sí sola que el trabajo se ejecutó ni que fue aceptado.
