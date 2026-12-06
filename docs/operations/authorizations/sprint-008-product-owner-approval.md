# Autorización del Product Owner — Sprint 008

- **Fecha:** 2026-12-04.
- **Repositorio:** `SalvadorAndrade/SpecForge`.
- **Rama de planificación revisada:** `planning/sprint-008-approval-lifecycle`.
- **HEAD revisado:** `c86b1bc0f0c98323ade575cbbfa8c34dca307c17`.
- **Presupuesto adicional:** USD 0.

## Alcance autorizado

El Product Owner autoriza la implementación local del objetivo Approval Lifecycle & Gate Resolution para S008-01..S008-06 y CA-008-01..CA-008-08, conservando los pesos aprobados de 15%, 20%, 15%, 15%, 20% y 15%. Autoriza commits locales y la publicación saneada de `feature/sprint-008-approval-lifecycle` con Draft PR hacia `main` únicamente si los controles vigentes permiten la publicación. No autoriza merge, release v0.1.1, cierre de Sprint 008, Numera MX, Sprint 009, Advanced, nuevos proveedores, infraestructura, servicios, dependencias permanentes o gasto.

El Product Owner acepta la dirección del ADR 0004 y el diagnóstico de causa raíz con estas precisiones: approvals reutilizables se vinculan a scope material estable y no a cada HEAD; trust store debe quedar fuera del control de escritura del proceso/agente y, de no poder verificarse, el resultado es `NEEDS_REVIEW`; adaptadores de permiso limitados a filesystem local y GitHub; acciones de riesgo alto requieren aprobación específica; G1/G2 consumen evidencia sin conceder permisos; la migración de MCP Redis es solo de lectura y su prueba real de publicación requiere autorización separada.

## Conservación de contratos e historial

Se conservan DC-001..DC-044, CACCP-001..CACCP-012, los contratos de aceptación global, el esquema v1 histórico y el tag `v0.1.0`. CA-008-01..08 son criterios aprobados del Sprint 008 y no reescriben AC-001..AC-011. Ningún registro v1 se eleva a auténtico por migración.

## Publicación condicionada

GitHub informa que el repositorio es público, mientras que `framework.yaml` mantiene `visibility: private`, `license: deferred` y `public_distribution_authorized: false`, y DC-012 difiere la licencia pública. Este registro no resuelve esa inconsistencia. No se usarán los cambios de Sprint 008 para autoaprobar su propia publicación. La publicación de rama/PR queda detenida si el control v0.1.0 de distribución pública continúa aplicando; deberá identificarse el control y conservarse el trabajo local hasta una resolución autorizada de gobernanza.

Esta autorización es un registro declarativo: no autentica por sí sola la identidad del Product Owner ni sustituye permisos efectivos del host o de GitHub.
