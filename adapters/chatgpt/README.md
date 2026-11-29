# ChatGPT recovery adapter

This adapter defines a read-only recovery procedure for a **new** ChatGPT conversation with authorized GitHub access. It does not assume a local filesystem, shell, Codex checkout or current conversation memory.

1. Confirm the authorized private repository, GitHub identity, branch and open PR from the PO's current authorization. Inspect `main` and the feature branch independently.
2. Read the branch's `AGENTS.md`, `framework.yaml`, `.specforge/context/current.json`, referenced checkpoint, and current handoff.
3. Verify checkpoint and handoff SHA-256 and every linked reference from that same branch. Use GitHub raw/file bytes where the available connector permits exact digest calculation; otherwise report digest verification `PENDING`.
4. Read referenced canonical planning, decision, acceptance and evidence documents. Distinguish executed, verified, reported and pending evidence.
5. Report project, branch, HEAD, sprint/task, decisions, scope, blockers, restrictions and exact next authorized action. Do not rely on the previous chat transcript.
6. Make no repository write, PR update, merge, sprint transition or external operation during this recovery check.

ChatGPT may have GitHub access through an explicitly authorized connector, but this is surface/account dependent. `READY` is not claimed unless all verifications are actually available. Cross-conversation recovery remains an empirical validation for CA-006-08 / AC-002.
