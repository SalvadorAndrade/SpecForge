# Política transversal de recursos IA — H-001

Política de diseño derivada de [DC-007](../architecture/adr/0001-approved-baseline.md); implementación pendiente. Aplica a investigación, discovery, specs, desarrollo, revisión y recuperación.

- Cada tarea declara complejidad, riesgo, tamaño de contexto y evidencia requerida. Elegir el modelo de menor costo capaz de cumplirlos; verificar disponibilidad real en el agente.
- Elegir esfuerzo de razonamiento proporcional: bajo para operaciones mecánicas, mayor para ambigüedad, arquitectura o seguridad. Modelo y esfuerzo se configuran por proyecto y tarea, sin fijar nombres comerciales en la arquitectura.
- Antes de ejecutar, registrar límites finitos de iteraciones, reintentos, tiempo y gasto adicional autorizado. Los valores se acuerdan según proyecto; no son límites universales. Agotar un límite detiene y genera checkpoint; no reinicia el contador silenciosamente.
- Cargar solo contexto y skills relevantes; referenciar documentos canónicos, reducir duplicación y usar lectura bajo demanda. Resumir con referencias verificables antes de compactación.
- Distinguir consumo incluido en suscripción, límites de uso y API facturable por consumo. Una suscripción no prueba API gratis ni capacidad disponible. Registrar modalidad, supuestos, fuente/fecha y desconocidos.
- Cualquier gasto adicional requiere aprobación explícita del PO antes del consumo. Sin evidencia del entitlement o presupuesto: no autorizar sobrecoste ni afirmar cuota disponible.
- Antes de pausa, interrupción prevista o límite de uso, persistir tarea, evidencia, cambios, límites consumidos/conocidos y próxima acción. Una interrupción abrupta solo permite recuperar hasta el último checkpoint persistido.
- Escalar a un modelo más costoso solo con razón documentada (riesgo, complejidad, fallo observado), alternativa considerada y presupuesto/permiso suficiente. Registrar resultado y costo conocido o estimado; no prometer ahorro garantizado.

No hay capacidad verificada de consultar/controlar cuotas GitHub, Codex u otros proveedores. Los límites manuales y controles de plataforma verificados se etiquetarán por separado. Sprint 004 implementa el comando de planificación local `specforge ai plan`; registra un plan y sus incógnitas, no ejecuta agentes ni mide consumo. Sprint 005 registraría consumo por tarea si se autoriza y Sprint 006 verificaría capacidad por adaptador. La observación de uso desconocido se reporta como desconocida, nunca cero. Véase el [contrato y limitaciones del Sprint 004](../architecture/advisors-and-cost-governance.md#ai-resource-plan).
