# Sprint 000 research index
Consultation date: 2026-11-25. See each document for primary sources and limitations.

| Task | Evidence | State |
|---|---|---|
| S000-01 Framework benchmark | benchmark.md | Documented |
| S000-02 Codex / Claude Code | agent-capabilities.md | Documented from official docs; local versions not tested |
| S000-03 Tool/skill audit | benchmark.md | Documented; GoalSpec unidentified, non-blocking (DC-008) |
| S000-04 Context persistence | recommendations.md | Documented |
| S000-05 Loops/readiness/progress | recommendations.md | Documented |
| S000-06 CI/costs | recommendations.md | Documented; account quota not checked |
| S000-07 MCP | recommendations.md | Initial optional catalog |
| S000-08 starters/deployment | benchmark.md | Documented; Numera fit not validated |
| S000-09 architecture/roadmap | architecture-roadmap.md | Baseline consolidated; see canonical architecture/roadmap |
| S000-10 risks/decisions/checkpoint | recommendations.md and ../operations/checkpoint.md | Documented, accepted |

Research artifact coverage: 10/10 tasks (100% documented synthesis). Remediation H-001..H-008 documented; Sprint 000 closed after independent review, explicit PO approval and confirmed squash merge of PR #1; see checkpoint for evidence. Functional validation remains pending. GoalSpec and future quota/stack decisions do not block this documentary review.

Limitations: no local Codex/Claude version test, no GitHub billing inspection, no starter trial. Compatibility in a vendor README is labeled “declared”, not independently verified. Pin tag/commit, checksum, license and security review before adoption.

## Entregables del Sprint 000

1. Benchmark de frameworks: [benchmark.md](benchmark.md).
2. Matriz de capacidades Codex vs. Claude Code: [agent-capabilities.md](agent-capabilities.md).
3. Evaluación de skills externas: [benchmark.md](benchmark.md).
4. Estrategia de persistencia de contexto: [recommendations.md](recommendations.md).
5. Estrategia de automatización y readiness: [recommendations.md](recommendations.md).
6. Estrategia CI/CD y control de costos: [recommendations.md](recommendations.md).
7. Catálogo MCP inicial: [recommendations.md](recommendations.md).
8. Evaluación de starters y deployment: [benchmark.md](benchmark.md).
9. Propuesta de arquitectura mínima: [architecture-roadmap.md](architecture-roadmap.md).
10. Roadmap acelerado para Numera MX: [architecture-roadmap.md](architecture-roadmap.md).
11. Registro de riesgos y decisiones pendientes: [recommendations.md](recommendations.md).
12. Checkpoint actualizado: [../operations/checkpoint.md](../operations/checkpoint.md).

## Remediación arquitectónica

- [Decisiones DC-001..DC-010 y pendientes](../architecture/adr/0001-approved-baseline.md).
- [Resolución H-001..H-008](architecture-remediation.md).
- [Gobernanza de IA](../operations/ai-resource-governance.md).
- [Roadmap oficial](../planning/roadmap.md) y [arquitectura](../architecture/overview.md).
- [Trazabilidad AC-001..AC-011](../specifications/traceability.md).
- [Catálogo MCP ampliado](mcp-catalog.md) y [selección de componentes](selection-policy.md).
