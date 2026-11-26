# Arquitectura y roadmap: referencias vigentes

La propuesta original de Sprint 000 está conservada en Git, commit 434786ead2532025a7283542aadfb126db103852. La línea base y separación Core/Advanced se consolidan en [arquitectura oficial](../architecture/overview.md), [decisiones aprobadas](../architecture/adr/0001-approved-baseline.md) y [roadmap oficial](../planning/roadmap.md). La aceptación se rastrea en [matriz AC](../specifications/traceability.md). Los módulos siguen sin implementación.

El camino funcional siguiente permanece orientativo hasta discovery y selección del piloto; el hito de inicialización ocurre tras Sprint 007. La definición exacta del dominio de Numera sigue pendiente: los ejemplos de numeración no son requisitos aprobados.

## Accelerated pilot path

1. Clarify Numera MX user/problem and meaning of the product; existing sources do not define these details.
2. Agree one representative numbering/correlation scenario and explicit exclusions.
3. Generate entirely synthetic records; define minimum data model, privacy/security risks and retention.
4. Compare local app vs SaaS and stack choices from requirements. Wasp Open SaaS is a candidate only if its stack/features fit.
5. Specify normal, duplicate/concurrent, boundary and failure cases with testable acceptance.
6. Pass scope/data/stack/deployment readiness; assign open risks and owners.
7. Build one local vertical slice after approval; proportional unit/integration tests; no real customers, authority integrations, payment or production.
8. Verify acceptance, evidence, drift and reproducibility; checkpoint.
9. Exit with reproducible demo, synthetic fixture generator, setup docs without secrets, visible deferred scope and PO acceptance.
