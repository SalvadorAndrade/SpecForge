# Arquitectura Sprint 001: CA/DC/AC trazabilidad

Criterios CA son propuestos para aceptar este sprint documental; no reemplazan AC del producto. [Plan y criterios CA](../planning/sprints/sprint-001.md). Aceptación funcional de AC permanece pendiente.

| CA | DC relacionadas | AC relacionadas | Tarea | Evidencia / validación |
|---|---|---|---|---|
| CA-001 | DC-001,005,006,007 | AC-004,007 | S001-01 | Principios con controles clasificados; revisar normas/excepciones |
| CA-002 | DC-003,005,010 | AC-004,006,009 | S001-02 | Componentes y flujos, Advanced aplazado |
| CA-003 | DC-003 | AC-001,009,011 | S001-03 | Runtime ADR comparativo y no vinculante |
| CA-004 | DC-009 | AC-010,011 | S001-04 | License ADR y capas separadas |
| CA-005 | DC-001,004,006,007,009 | AC-001,007,009,011 | S001-05 | JSON Schema/fixtures; validar JSON ahora, semántica tras elegir validator |
| CA-006 | DC-001,003,004,009 | AC-001,009,010,011 | S001-06 | Ownership/path/collision contract y escenarios de test |
| CA-007 | DC-001,002,005,007 | AC-002,003,005,008 | S001-07 | Contratos conceptuales y efectos permitidos |
| CA-008 | DC-001,005,006,007 | AC-004,007,008 | S001-08 | Tabla de transiciones/permisos y recuperación |
| CA-009 | DC-005,006 | AC-004,005,007,008,009,010 | S001-09 | Estrategia local proporcional, sin CI |
| CA-010 | DC-001..010 | AC-001..011 | S001-10 | Índice de evidencias, pendientes, riesgos y alcance S002 |

AC-001: diferentes stacks/configuraciones → CA-002/005/006; AC-002/003/008: continuidad y handoff → CA-007/008 y futura implementación 002/006; AC-004/005: readiness/progreso → CA-002/007/008/009; AC-006: drift → CA-002 (Advanced diferido); AC-007: límites costos/permisos → CA-001/005/008/009; AC-009/010: independencia y no-overwrite → CA-005/006/009; AC-011: varios tipos/repos → CA-003/004/005/006. Las CA de arquitectura especifican cómo validar después; no declaran AC satisfechas.
