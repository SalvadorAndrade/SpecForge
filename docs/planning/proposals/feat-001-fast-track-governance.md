# FEAT-001 — Fast-Track Governance

**Estado:** iniciativa de producto candidata; no priorizada, no aprobada y no asignada.
**Posible ubicación:** evaluación futura como candidato de Sprint 010, sujeta a resultados del piloto y autorización del Product Owner.
**Presupuesto:** por determinar; no se solicita gasto adicional.

## Objetivo de exploración

Evaluar una experiencia de gobernanza proporcional para proyectos pequeños que reduzca carga administrativa y repetición de contexto sin eliminar controles obligatorios, aceptación independiente o trazabilidad.

## Temas a evaluar

- Perfiles **Fast-Track**, **Standard** y **Enterprise**, con diferencias visibles de artefactos y rigor, sin dar a un perfil capacidad para eludir políticas de mayor prioridad.
- Aprobaciones consolidadas para scopes acotados, evitando repetir la misma autorización por cada actividad ya cubierta.
- Documentación proporcional al riesgo y reutilización de evidencia vigente con procedencia, revisión y expiración explícitas.
- Generación de registros derivados de evidencia canónica, sin fabricar aprobación, actor, ejecución o dictamen.
- Simplificación de transiciones y recuperación mediante CACCP híbrido, reutilizando los checkpoints y handoffs existentes.
- Medición futura de pasos administrativos y contexto transferido si existe instrumentación verificable; no asumir porcentajes de ahorro ni reducir cuotas/costos sin medición.

## Salvaguardas que deben conservarse

1. Un perfil pequeño no puede eliminar identidad, aprobación, permiso efectivo, controles técnicos obligatorios ni revisión independiente cuando sean exigibles.
2. La aprobación consolidada se limita a un scope material explícito; cambios materiales requieren nueva decisión.
3. `READY`, evidencia reportada, hash correcto y transferencia de contexto no conceden permisos.
4. Los registros generados automáticamente son proyecciones de evidencia existente y se etiquetan como derivados; no crean evidencia de ejecución.
5. Los estados desconocidos permanecen desconocidos. Fallos de autenticidad, permisos o integridad no se rebajan silenciosamente.

## Casos candidatos

- Un proyecto pequeño sintético con flujo local y pocos servicios, para comparar carga operativa sin inferir seguridad de un fixture.
- MCP PostgreSQL como candidato futuro de observación de eficiencia, solo con autorización independiente del propietario; no fue inspeccionado ni modificado en esta iniciativa documental.

## Preguntas previas a cualquier sprint

- ¿Qué controles son invariantes en los tres perfiles y cuáles pueden reducirse por riesgo?
- ¿Qué evidencia puede reutilizarse y cómo se determina vigencia e invalidación selectiva?
- ¿Qué identidad y política protegida autorizan aprobaciones declarativas de bajo riesgo?
- ¿Cómo se preservan G1/G2, G3 e independencia de revisión en Fast-Track?
- ¿Cómo se miden carga administrativa y contexto transferido sin convertir métricas parciales en promesas de ahorro?

No se proponen criterios oficiales, pesos, una nueva DC ni implementación. La iniciativa no amplía Sprint 008 ni autoriza Sprint 010.
