# Arquitectura de referencia

Línea base: [decisiones aprobadas](adr/0001-approved-baseline.md). Plan: [roadmap oficial](../planning/roadmap.md). Todo módulo sigue sin implementación funcional verificada.

Core contempla manifiesto de proyecto y roles configurables, documentos y evidencia versionados, checkpoint/restore/handoff, discovery, gates deterministas locales, gobierno de costos, specs/tareas/progreso, adaptadores/skills y bootstrap independiente. La selección de runtime queda pendiente en Sprint 001. El flujo inicial es secuencial, con revisión humana.

El validador propuesto verifica estructura, referencias y evidencia; la revisión semántica sigue requiriendo aceptación independiente. La política transversal de [recursos IA](../operations/ai-resource-governance.md) aplica a todos los flujos. La compatibilidad de agentes sigue documental hasta validar Sprint 006.

Bootstrap Core inspeccionará destinos, mostrará plan de archivos y rechazará colisiones con archivos personalizados sin escribir parcialmente. Pruebas requeridas: contenido preexistente idéntico antes/después del rechazo y directorio destino protegido. El mecanismo avanzado de actualización y resolución de conflictos se difiere; no se difiere esta protección básica.

Advanced agrupa automatización y servicios opcionales según roadmap. Un índice remoto futuro será derivado, reconstruible y ligado a path/commit/validez; no será autoridad. No hay DB remota, hooks o MCP requeridos para Core.

Aceptación y dependencias: [matriz AC](../specifications/traceability.md). Selección de componentes: [mecanismo](../research/selection-policy.md).
