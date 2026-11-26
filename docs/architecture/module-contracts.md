# Contratos lógicos entre capacidades — S001-07 proposal

Status: conceptual interfaces for review, no executable API. A grouped in-process module boundary is sufficient; no service/network contract is implied. Canonical data structures are Git documents plus manifest schema. Ownership of acceptance remains with reviewer/PO.

| Capability / operation | Inputs and preconditions | Output / postcondition | Dependencies and errors | Authorized effects |
|---|---|---|---|---|
| Discovery / capture | Owner request, active project context; identify missing answers | Brief, assumptions and open questions; no invented approval | Project model; returns NEEDS_INPUT or CONFLICT | Local document draft only with user instruction |
| Advisor / recommend | Brief, constraints, dated candidate evidence; state criteria | Alternatives, trade-offs, sources, unknowns and recommendation | Registry and budget policy; UNKNOWN evidence stays unknown | Read-only by default; writes recommendation only if authorized |
| Readiness / evaluate | Manifest and required docs present; profile known | READY/BLOCKED/NEEDS_REVIEW and reasons, source commit | Schema/reference checker; malformed/missing input fails closed | Read-only; report artifact only when authorized |
| Spec Engine / define | Accepted brief/decision and scope | Spec and acceptance IDs linked to sources | Manifest and requirement conventions; contradictory requirements -> BLOCKED | Local draft |
| Sprint Engine / plan-transition | Accepted scope, task weights sum 100, dependencies resolved | Sprint plan/status proposal and transition reason | State policy; invalid transition rejected | Local plan; start/close status requires authorized actor |
| Context Manager / checkpoint-restore | Git identity/status and task state; references resolvable | Checkpoint/handoff with branch+commit, state, decisions, next step | Git/filesystem; stale HEAD or missing evidence -> STALE/BLOCKED | Read files; checkpoint writes only inside approved repo |
| Progress Tracker / calculate | Sprint plan, weights, acceptance status and evidence | Coverage, validated items, accepted progress separately | Reviewer evidence; unknown acceptance stays 0 accepted | Read-only calculated report |
| Registry / recommend-skill | Project type/stack/requirements/maturity/risk and candidate metadata | Ranked candidates, license/dependency/security/cost/agent fit | Approved allowlist/source; incomplete metadata => NEEDS_REVIEW | Read-only; no install/activation |
| Registry / select-MCP | Specific need and candidate/server/tool scopes | Inactive selection plan and permission matrix | Auth/transport policy; missing scope => BLOCKED | No connection or activation unless separately authorized |
| Adapter / describe-capability | Neutral workflow and detected/reported agent surface/version | Supported/manual/unsupported map and instructions | Host docs and empirical test; capability uncertain => UNKNOWN | Invoke only within effective sandbox/approval policy |
| CI governance / estimate | Risk suite, runner OS/minutes, verified quota/prices | Cost range, assumptions and recommended triggers | Current billing evidence; unknown quota not treated as free | No workflow writes in this sprint |
| Bootstrap / plan-create | Approved manifest, destination root, template provenance; readiness passed | Dry-run file plan, conflicts, ownership map | Filesystem and schema; traversal/collision => BLOCKED | Read-only plan. Creation only after separate approved implementation task |
| Bootstrap / apply | Confirmed plan, destination revalidated, all conflicts resolved | Independent project tree and provenance | Atomic staging/rollback; failure => no partial success claim | Local writes inside root only, with explicit confirmation |
| Review / accept-evidence | Criteria, change/evidence commit, reviewer identity | Accepted/rejected with reason and criterion links | Independent reviewer; implementer cannot self-approve where review required | State transition only; no content mutation implicit |

Common error envelope: code, concise message, affected artifact/criterion, recoverable boolean, suggested next action. Errors include INVALID_INPUT, MISSING_EVIDENCE, STALE_SOURCE, PERMISSION_DENIED, OUT_OF_SCOPE, CONFLICT, COST_UNAPPROVED, UNSUPPORTED_CAPABILITY and PARTIAL_ROLLBACK. Never swallow failure or claim output that was not persisted.

Each operation declares effect class: READ, LOCAL_WRITE, EXTERNAL_WRITE, COSTED. External writes/costed actions require explicit approval and real platform authorization. Status/README output is not authorization.
