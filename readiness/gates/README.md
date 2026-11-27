# Readiness gates

Sprint 003 implements deterministic, read-only checks for G0 Discovery, G1 applicable architecture/stack/deployment/starter/budget, and G2 runtime, acceptance, context, evidence and activity readiness. Each report includes stable check IDs, applicability, severity, evidence, owner and recovery reason.

Mandatory controls come from the versioned activity/risk minimum policy. Profiles may add applicable checks but cannot remove minimums. Deployment is conditional on a deploy activity; starter is conditional on initialization. Acceptance IDs resolve through an identity-bound project catalog and digest-bound evidence, not by searching arbitrary text. Reports identify canonical input digests, repository/project, context commit, policy version and evaluation time; they are not persisted or grants of authority.

G3 sprint evidence, G4 release security/migrations/rollback, and G5 production authorization are not implemented; requesting them returns `BLOCKED` with `NOT_IMPLEMENTED`. The engine reports declared approval evidence but cannot authenticate an actor or enforce OS/repository permissions. A `READY` gate result does not authorize an operation and does not change global framework readiness.
