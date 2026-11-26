# Generated project structure and ownership — S001-06 accepted baseline

SpecForge master and generated project are independent repositories. Bootstrap copies approved, versioned templates into a destination; the pilot is not a framework dependency.

Suggested layout:
- .specforge/manifest.json, schema/version/provenance and project config.
- AGENTS.md, CLAUDE.md, .agents/skills/ or native agent adapters pointing to canonical workflows.
- docs/product/, docs/architecture/adr/, docs/specifications/, docs/planning/, docs/quality/, docs/security/, docs/operations/.
- evidence/ for artifacts or path/commit references; large logs excluded by default.
- src/, tests/, build/deployment files owned by application team.
- .specforge/custom/ for user-owned extensions where supported.

| File class | Owner | Rule |
|---|---|---|
| Manifest inputs and custom extensions | Project owner | Bootstrap never overwrites |
| SpecForge version/provenance and managed scaffolding | Generator until detached or edited | Ownership recorded in lock; updates explicit |
| Product docs, ADR, acceptance, checkpoint | Project team | Initial template only |
| Agent adapter files | Project owner, may reference generated defaults | Never reset without explicit plan |
| Application source/tests/deployment | Project maintainers | Not owned by bootstrap |
| Evidence | Implementer/reviewer per record | Append/link commit; do not replace accepted evidence silently |

## Write safety contract

Canonicalize authorized root and targets; reject absolute paths, traversal, symlinks and targets resolving outside root. Inventory collisions and ownership, show dry-run. Default all-or-nothing abort on any existing unowned/custom path. Stage output under destination filesystem, validate, recheck collisions to reduce TOCTOU, then atomic per-file/transaction rename where supported. If no atomic multi-file transaction exists, journal and rollback; rollback failure is BLOCKED. Any replacement of generator-owned file requires separately approved preview and recoverable backup/commit.

Sprint 002 implements and tests these controls for its local checkpoint/handoff store. General project bootstrap/write protection remains unimplemented and is owned by its later authorized phase. Filesystem behavior is platform-dependent; the context store does not claim universal multi-file transactions or hostile concurrent filesystem protection.
