# Agent-neutral handoff

This document defines how to package a transfer with the existing Context Engine. The cross-session rules are canonical in [CACCP](continuity.md); the JSON contracts are [context-handoff.schema.json](../../src/specforge/schemas/context-handoff.schema.json) and [context-handoff-v1.1.schema.json](../../src/specforge/schemas/context-handoff-v1.1.schema.json). Local commands and storage behavior are documented in [Context Engine operations](../../docs/operations/context-engine.md).

A handoff is immutable and identifies one source checkpoint. Its content includes project/repository identity, branch and context commit, logical sender/recipient, task, authorized scope, completed and pending work, evidence, blockers, constraints and next action. New records include a digest over canonical content.

Before acting, the recipient verifies the current pointer and checkpoint digest, handoff integrity, repository identity, authorized branch/PR, HEAD relation, referenced document hashes and expiry. Evidence is labeled executed, verified, reported or pending as defined by CACCP. A handoff transmits context only: it does not authenticate an actor, grant permission, extend Product Owner approval or override host/platform controls. Listed operations must remain within both source checkpoint and handoff scope and resolve an authorization reference.

Do not copy chat transcripts, secrets, environment values or unnecessary private content. Do not edit historical records. Unpersisted local work is explicitly reported and cannot be recovered from a committed checkpoint. Checkpoint timing and session recovery follow CACCP-004/005; no hook is assumed.
