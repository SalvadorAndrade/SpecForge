# Selección de skills y starters — H-005

Mecanismo de recomendación para Sprint 004 (stack/starters/costo) y 006 (skills/adaptadores). Referencia: [DC-009](../architecture/adr/0001-approved-baseline.md). Ninguna recomendación instala herramientas automáticamente.

1. Registrar tipo de proyecto (local, SaaS, API, web, etc.), stack elegido o candidatos, requisitos funcionales, madurez y riesgo. Evitar seleccionar por popularidad.
2. Comparar candidatos con requisitos: cobertura, funcionalidades sobrantes, alternativas más simples, mantenimiento y costo de remover/acoplar componentes.
3. Por artefacto fijar origen/tag/commit, licencia y derechos de redistribución, dependencias/runtime, agente/superficie/versiones, permisos/scripts/hooks/red/telemetría y seguridad. Desconocido impide adoptar hasta revisión.
4. Estimar contexto, skills cargados, número de llamadas/iteraciones, uso de subagentes y modalidad suscripción/API según [gobernanza IA](../operations/ai-resource-governance.md). No afirmar consumo exacto sin medición.
5. Proponer adoptar/adaptar/aplazar/descartar con evidencia, trade-offs y responsable; PO revisa y aprueba alcance/costos/permisos antes de instalar cualquier externo.
6. Validar en aislamiento y con datos sintéticos en el sprint autorizado, registrar compatibilidad empírica y bloqueo/rollback. Cargar únicamente skills pertinentes a la tarea.

| Candidato investigado | Condición de recomendación | Evaluación necesaria |
|---|---|---|
| Agent Skills | Formato común según decisión; contenido de terceros se selecciona aparte | Descubrimiento, licencia por skill, metadata y scripts |
| Spec Kit | Necesidad de artefactos/workflows SDD | Sobrecarga CLI, generación de archivos, permisos y alternativa OpenSpec |
| OpenSpec | Cambios rastreables y proceso SDD ligero | Equivalencia de artefactos, comandos y compatibilidad |
| Impeccable | UI y requisitos de calidad visual | Compatibilidad, costo de contexto, licencia y hook opcional |
| Superpowers | Técnicas de discovery/review que aporten evidencia | Iteraciones/subagentes, scripts, telemetría y costo |
| Starters del benchmark, incluido Open SaaS | Stack/requisitos aprobados | Licencias, módulos innecesarios, datos, proveedores, upgrades y gasto |

Estado de candidatos: [benchmark](benchmark.md). No se selecciona una herramienta definitiva en esta remediación.
