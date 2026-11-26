# Remediación de revisión arquitectónica

Fecha: 2026-11-25. Segunda revisión independiente: aprobada técnicamente por ChatGPT sobre PR #1, commit b295a2919a5685f9881f759388a7cb68d3dc325f. DC-001..DC-010 aprobadas por PO. H-001..H-007 aceptados o diferidos justificadamente. H-008 tuvo observación menor de continuidad, resuelta en este cierre al retirar instrucciones ya ejecutadas del checkpoint. Alcance autorizado: documentación del PR #1 sobre base revisada 434786ead2532025a7283542aadfb126db103852. Resolución documental sujeta a segunda revisión independiente; no equivale a cierre o implementación.

| Hallazgo | Estado documental | Evidencia |
|---|---|---|
| H-001 | Resuelto; aplicación funcional futura | [Gobernanza IA](../operations/ai-resource-governance.md) |
| H-002 | Resuelto | [Roadmap oficial y mapeo original](../planning/roadmap.md) |
| H-003 | Resuelto; validaciones AC pendientes | [Matriz AC de 11 criterios](../specifications/traceability.md), [protección Core](../architecture/overview.md) |
| H-004 | Resuelto; integraciones no verificadas | [Siete candidatos MCP](mcp-catalog.md) |
| H-005 | Resuelto; selección/instalación futura por proyecto | [Mecanismo de selección](selection-policy.md) |
| H-006 | Resuelto mediante plan; ejecución diferida a 006 | [Criterios empíricos](agent-capabilities.md) |
| H-007 | Resuelto; no bloqueante | [DC-008](../architecture/adr/0001-approved-baseline.md), [benchmark](benchmark.md) |
| H-008 | Resuelto: eliminadas instrucciones obsoletas de investigar, revisar diff, commit/push y actualizar PR | [Checkpoint vigente](../operations/checkpoint.md) |

Decisiones aprobadas: [registro DC canónico](../architecture/adr/0001-approved-baseline.md). Dictamen técnico de segunda revisión aprobado en el commit referido arriba. No se repitió investigación ni se verificaron capacidades funcionales. Estado antes del merge: listo para cierre, todavía abierto. Solo después del squash merge autorizado se registrará cerrado; si el merge falla o queda pendiente, permanece abierto.
