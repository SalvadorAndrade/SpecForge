# Arquitectura Sprint 001: CA/DC/AC trazabilidad

CA-001..CA-010 aceptados documentalmente (100% ponderado) en revisión independiente del HEAD dc9ab067f0a00997643979fdfaa3041996fb0444; no reemplazan AC del producto. [Plan y criterios CA](../planning/sprints/sprint-001.md). Aceptación funcional de AC permanece pendiente.

| CA | DC relacionadas | AC relacionadas | Tarea | Evidencia / validación |
|---|---|---|---|---|
| CA-001 | DC-001,005,006,007,014 | AC-004, AC-007 | S001-01 | CF-001..019; enforcement documental/determinista/plataforma separado |
| CA-002 | DC-003,005,010..014 | AC-004, AC-006, AC-009 | S001-02 | Core/Advanced, baseline Python/JSON/local-first y licencia diferida |
| CA-003 | DC-011,013,014 | AC-001, AC-009, AC-011 | S001-03 | ADR 0002 comparison, runtime approval and verified JSON Schema candidate |
| CA-004 | DC-012 | AC-010, AC-011 | S001-04 | ADR 0003 comparison, public license deferred, no distribution authorized |
| CA-005 | DC-001,004,006,007,009,011,013 | AC-001, AC-007, AC-009, AC-011 | S001-05 | Schema, discovery/approved/negative fixtures, semantic and filesystem boundary |
| CA-006 | DC-001,003,004,009,011,013 | AC-001, AC-009, AC-010, AC-011 | S001-06 | Ownership/path/collision contract and future platform tests |
| CA-007 | DC-001,002,005,007,011,014 | AC-002, AC-003, AC-005, AC-008 | S001-07 | Logical contracts and explicit AI Resource Governance contract |
| CA-008 | DC-001,005,006,007,014 | AC-004, AC-007, AC-008 | S001-08 | Entity state transitions, permissions, rejection/reopen/recovery/invalidation |
| CA-009 | DC-005,006,014 | AC-004, AC-005, AC-007, AC-008, AC-009, AC-010 | S001-09 | Proportional local validation, URI checker, no required CI |
| CA-010 | DC-001..014 | AC-001..011 | S001-10 | H001 remediation matrix, CA evidence, risks and preliminary S002 scope |

AC-001: diferentes stacks/configuraciones → CA-002/003/005/006; AC-002, AC-003 y AC-008: continuidad y handoff → CA-007/008 y futura implementación 002/005/006; AC-004 y AC-005: readiness/progreso → CA-002/007/008/009; AC-006: drift → CA-002 (Advanced diferido); AC-007: límites costos/permisos → CA-001/005/007/008/009; AC-009 y AC-010: independencia y no-overwrite → CA-005/006/009; AC-011: varios tipos/repos → CA-002/003/004/005/006. DC-011..014 se conectan con los contratos de runtime, formato, licencia y validación local. Las CA de arquitectura especifican cómo validar después; no declaran AC satisfechas ni habilitan implementación.
