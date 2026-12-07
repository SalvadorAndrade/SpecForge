# Agent-neutral handoff

This document defines how to package a transfer with the existing Context Engine. The cross-session rules are canonical in [CACCP](continuity.md). Its versioned JSON contracts (`context-handoff.schema.json` and `context-handoff-v1.1.schema.json`) are loaded from the installed SpecForge package. Local commands and storage behavior are documented in [Context Engine operations](../../docs/operations/context-engine.md).

A handoff is immutable and identifies one source checkpoint. Its content includes project/repository identity, branch and context commit, logical sender/recipient, task, authorized scope, completed and pending work, evidence, blockers, constraints and next action. New records include a digest over canonical content.

Before acting, the recipient verifies the current pointer and checkpoint digest, handoff integrity, repository identity, authorized branch/PR, HEAD relation, referenced document hashes and expiry. Evidence is labeled executed, verified, reported or pending as defined by CACCP. A handoff transmits context only: it does not authenticate an actor, grant permission, extend Product Owner approval or override host/platform controls. Listed operations must remain within both source checkpoint and handoff scope and resolve an authorization reference.

Do not copy chat transcripts, secrets, environment values or unnecessary private content. Do not edit historical records. Unpersisted local work is explicitly reported and cannot be recovered from a committed checkpoint. Checkpoint timing and session recovery follow CACCP-004/005; no hook is assumed.

## Transfer modes

Follow the three normative modes in [CACCP](continuity.md): Bootstrap Transfer is required for a receiver's first collaboration in a project; Remote Recovery is preferred for later work when the authorized branch can be read; Fallback Transfer is used when remote recovery is unavailable and must preserve unverified facts as reported or pending. These are delivery choices over the existing checkpoint/handoff records, not new schemas or approvals. None authenticates a person, grants effective permission, changes G1/G2 or constitutes independent acceptance.
