# Benchmark: frameworks, skills and starters
Consulted 2026-11-25. Revalidate mutable versions before adoption.

## Frameworks

| Candidate | Evidence/version | License/cost/dependencies | Compatibility, risk, complexity | Recommendation |
|---|---|---|---|---|
| GitHub Spec Kit | Original repo https://github.com/github/spec-kit ; releases showed v1.4.4 dated Nov 23, 2026; frequent activity. | MIT (https://github.com/github/spec-kit/blob/main/LICENSE). No license fee; Python/uv, model use, extensions and maintenance cost remain. | CLI, templates, workflows, extensions; integrations evolve. Review installer/scripts and each extension. Medium/high complexity if adopted whole. | Adapt artifacts/patterns; don’t require its CLI or ecosystem in minimum core. Compare against OpenSpec in a later controlled spike. |
| OpenSpec | https://github.com/Fission-AI/OpenSpec ; package.json declares MIT; releases active in Nov 2026. | MIT; Node/npm and agent/model costs. | FAQ claims 30+ assistants including Codex and Claude Code; claimed compatibility is not independently tested here. CLI generates skills/commands. Low/medium complexity; pin version and audit generated files. | Adapt change workflow; run same synthetic feature through both harnesses before choosing. |
| Superpowers | https://github.com/obra/superpowers ; active releases; README says MIT. | No license fee; subagent calls/iterations can increase model use. | Skills and opinionated methodology for Claude Code, Codex, others; release notes reveal harness-specific fixes. Review scripts and optional telemetry. Medium complexity. | Defer as default; selectively reuse brainstorm/TDD/review practices after cost/quality measurement. |
| BMAD Method | https://github.com/bmad-code-org/BMAD-METHOD ; active changelog. | Exact license not confirmed adequately in this pass; runtime/model costs apply. | Modular multi-role process; broad support is project-claimed. High surface area and complexity. | Defer; reference workflows only until license, version, token use and Codex/Claude support are verified. |
| GoalSpec / GoalSPEC | Searches did not uniquely identify the named project. Results include academic GoalSPEC for adaptive systems, possibly unrelated. | Not verifiable. | Do not infer identity, licensing, compatibility or costs. | S000-03 blocker: request exact URL/meaning. Provisionally compare goal-oriented requirements with EARS, stories+acceptance, Spec Kit/OpenSpec only after clarification. |

Spec Kit is broader/extensible; OpenSpec appears more change-focused. Neither by itself guarantees governance, reliable checkpoints or verified progress. No CLI was executed.

## Skills, memory and evaluation

| Item | Source/license/version | Dependencies/security/compatibility | Recommendation |
|---|---|---|---|
| Agent Skills | Format spec https://agentskills.io/specification ; source https://github.com/agentskills/agentskills . Requires SKILL.md with YAML name/description; support files optional. | A format is not a blanket license for skill contents. Codex and Claude document support; discovery, optional fields and invocation differ. Skills may ship scripts/dependencies. Review origin, license and scripts. | Adopt as exchange format; allowlist sources, pin versions, review scripts and keep them inactive by default. |
| Impeccable | https://github.com/pbakaus/impeccable ; repo shows Apache-2.0 and declares Codex/Claude Code support. | Skills/CLI, commands and optional detector hook. No license fee; agent/tool costs remain. Audit executable hook before use. Low complexity for selected Markdown skills, medium with CLI/hook. | Defer as optional for a UI project; consider critique/audit skills only after review; no automatic hook. |
| Claude Mem | https://github.com/thedotmack/claude-mem ; Apache-2.0 LICENSE; current docs describe Codex provider. Exact tested release not pinned. | Hooks, worker, local DB/indexing, transcript/context capture and model calls; privacy, retention, permissions and cost surface. High complexity; Codex compatibility is project-declared. | Defer for Numera; Git stays authoritative. Any trial must review privacy/retention/deletion, local ports, model billing, scripts and export. |
| Anthropic skill examples | https://github.com/anthropics/skills ; individual license terms differ; a sample LICENSE.txt ties use to Anthropic service agreement and imposes reuse limits. | Do not assume all repo content is permissively licensed or redistributable. | Read for ideas; verify the individual skill license before copying. |

## Starter/deployment benchmark

| Candidate | Evidence | Fit and cost | Recommendation |
|---|---|---|---|
| Wasp Open SaaS | https://github.com/wasp-lang/open-saas ; repo declares MIT/free; Wasp, React, Node, Prisma; includes SaaS features such as auth/payments. | Good only if Numera chooses SaaS web and accepts that stack. Payment/provider configuration and hosting are not free by implication; synthetic data only. Framework coupling and feature removal/upgrade burden. | Evaluate after requirements/stack approval; do not install or default to it now. |
| Stack-specific open starter | Each source/tag/license differs. | Saves time when stack is selected; risks stale dependencies, vendor lock-in, paid services, secrets/examples and difficult upgrades. | Review pinned commit, dependencies, license, auth/payments, deployment and CI after stack selection. |
| Local-first pilot | No new hosting bill for local development; existing model/agent costs still apply. | Validates domain rules with synthetic fixtures, but not production operations or multi-user reliability. | Preferred baseline before new services. Local, on-prem, VPS, PaaS, serverless, SaaS and hybrid remain available. |

Sources: https://github.com/wasp-lang/open-saas and READMEs/licenses/releases linked above. No vendor pricing was quoted and no starter was run.

## Otros starters reutilizables

| Starter | Fuente/licencia/versión observada | Stack, costo, riesgos y compatibilidad | Recomendación |
|---|---|---|---|
| Cookiecutter Django | https://github.com/cookiecutter/cookiecutter-django ; BSD-3-Clause. Pyproject observado version 2026.11.6 y Python 3.14, evidencia de mantenimiento cercano a la fecha. | Plantilla Python/Django con opciones y configuración de despliegue/CI; requiere Cookiecutter/Python y revisión de opciones. No es framework neutral; sus opciones pueden incorporar servicios externos. No afirma compatibilidad de agentes específicos. | Candidato si Numera decide Django; comparar configuración generada y dependencias en un spike posterior. |
| create-t3-app | https://github.com/t3-oss/create-t3-app ; licencia MIT observada en LICENSE. CLI para iniciar Next.js full-stack tipado. | JavaScript/TypeScript, Node/npm y stack T3; sin cuota de plantilla, pero servicios, agente y despliegue pueden costar. No es SaaS completo ni neutral de stack. | Candidato si requisitos eligen Next.js/T3; no introducir hasta fijar stack. |
| Next.js SaaS starter | https://github.com/nextjs/saas-starter ; licencia MIT visible en LICENSE. README describe Next.js, auth, Stripe y dashboard. | Acoplamiento Next.js; Stripe y deploy config dependen de cuentas/servicios. Costo de licencia cero no equivale a despliegue gratis. | Comparar solo si SaaS web y cobros son requisitos; desactivar claves reales y pagos para demo sintética. |

Fuentes técnicas: https://github.com/cookiecutter/cookiecutter-django/blob/main/pyproject.toml ; https://github.com/t3-oss/create-t3-app/blob/main/LICENSE ; https://github.com/nextjs/saas-starter/blob/main/LICENSE . Ninguno se instaló ni ejecutó.
