# SpecForge diagrams

Conceptual diagrams of Core flows documented for the v0.1.0 scope. A gate, result or artifact does not grant permission by itself.

## 1. Core architecture

```mermaid
flowchart LR
    U[Owner and team] --> C[SpecForge Core]
    C --> D[Discovery and Manifest]
    C --> R[Readiness]
    C --> B[Bootstrap Engine]
    C --> S[Spec and Sprint Engines]
    C --> A[Advisors and Governance]
    C --> X[Skills and Agent Adapters]
    C --> K[Context Engine]
    D --> G[(Project Git and filesystem)]
    R --> G
    B --> G
    S --> G
    A --> G
    X --> G
    K --> G
```

## 2. Discovery and Project Manifest

```mermaid
flowchart TD
    P[Goal, users and constraints] --> D[Discovery brief]
    D --> V{Contract validation}
    V -->|Missing or contradictory data| Q[Owner clarification and review]
    Q --> D
    V -->|Consistent for scope| M[Versioned Project Manifest]
    ADR[Applicable decisions and approvals] --> M
    M --> G[(Project repository)]
```

## 3. Readiness gates

```mermaid
flowchart LR
    G0[G0 Discovery] --> G1[G1 scope and approval]
    G1 --> G2[G2 specification and evidence]
    G2 --> G3P[G3 pre-close]
    G3P --> G3F[G3 final-close]
    G3F --> C[Separately authorized closure]
    G2 -. not implemented .-> G4[G4 BLOCKED]
    G4 -. not implemented .-> G5[G5 BLOCKED]
    X[UNKNOWN or blocker] --> N[Correct, review or stop]
    G0 --> X
    G1 --> X
    G2 --> X
    G3P --> X
    G3F --> X
```

## 4. Bootstrap plan, approval and apply

```mermaid
flowchart TD
    I[Discovery, Manifest, profile and pinned sources] --> P[Read-only Bootstrap plan]
    P --> V[Validate digest, inputs, inventory and destination]
    V --> R[Plan and risk review]
    R --> A[Plan-bound declarative approval]
    A --> C[Revalidate approval, sources and bundle]
    C -->|Valid and effective local permissions| W[Local Bootstrap apply]
    C -->|Stale, incompatible or unauthorized| B[Blocked; no scope expansion]
    W --> O[Project and operation evidence]
```

## 5. Sprint and governed execution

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

Transitions are declarative and checked against scope, dependencies, evidence, approval and applicable readiness. The next task can be recommended; the engine does not run it automatically.

## 6. Context Engine

```mermaid
flowchart LR
    G[(Git: branch, HEAD and tree)] --> C[Canonical checkpoint]
    R[Evidence references] --> C
    C --> H[Context identity and hashes]
    H --> P[Current pointer]
    P --> X[Restore and context-audit]
    C --> O[Neutral handoff]
    O --> X
    X -->|Current| N[Continue with next activity]
    X -->|Stale, divergent or incomplete| Q[NEEDS_REVIEW or BLOCKED]
```

## 7. CACCP: recover before continuing

```mermaid
flowchart TD
    S[Start a session] --> I[Identify authorized repository, account, branch and PR]
    I --> H[Read checkpoint, references and handoff]
    H --> V[Verify digests, hashes, ancestry and working tree]
    V --> D{Do scope and authorization match?}
    D -->|Yes| C[Recover goal, state, limits and next action]
    D -->|No| R[Record discrepancy and stop dependent operations]
    C --> W[Work only within approved scope]
```

## 8. Checkpoint and handoff

```mermaid
sequenceDiagram
    participant E as Canonical evidence
    participant CE as Context Engine
    participant G as Git
    participant N as New session
    E->>CE: Seed with references, state and constraints
    CE->>CE: Validate schema, identity and references
    CE->>G: Persist checkpoint, hashes and pointer
    CE->>G: Create handoff linked to checkpoint
    N->>G: Read checkpoint and handoff
    N->>CE: Restore, audit and validate handoff
    CE-->>N: Current context or review reasons
    Note over CE,N: allowed_operations empty; permission_grant false
```

## 9. Configurable roles: owner, architect and agents

```mermaid
flowchart LR
    PO[Product Owner: authorizes scope] -->|explicit decision| R[(Repository and canonical records)]
    R --> P[Planning agent]
    P --> R
    R --> A[Architect: independent review]
    A -->|decision and limits| R
    R --> I[Implementation agent]
    I -->|changes and tests| R
    R --> V[Verifier or receiving agent]
    V -->|review, no self-acceptance| R
    PO -->|accept, reject or stop| R
```

This illustrates separation of responsibilities; roles and agents are configured per project. A declared role does not authenticate a person.

## 10. Advisors and governance

```mermaid
flowchart LR
    N[Needs and constraints] --> C[Versioned catalogs]
    E[Evidence, license, compatibility and cost] --> C
    C --> A[Deterministic evaluation]
    A --> O[Explainable recommendation and limits]
    O --> H[Human review and approval]
    H --> P[Plan subject to readiness and authorization]
    P --> X[Explicit operation when authorized]
    U[Unknown or stale evidence] --> O
```

## 11. Traceability REQ to REVIEW

```mermaid
flowchart LR
    REQ[REQ] --> SPEC[SPEC]
    SPEC --> AC[AC]
    AC --> TASK[TASK]
    TASK --> TEST[TEST or validation]
    TEST --> EVD[EVD with provenance and hashes]
    EVD --> REVIEW[Independent REVIEW]
    REVIEW --> STATE[Derived effective state and progress]
```

Validation methods may be automated, manual, documentary, static or functional depending on the criterion and risk. A file or reference alone does not prove execution or acceptance.
