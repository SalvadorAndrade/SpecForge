# State transitions and permissions — S001-08 proposal

Status: policy model, no executable state engine. A state change is an event with actor, prior/new value, timestamp, evidence/commit and reason. Persist in Git artifacts; no state is inferred from chat.

## Entity state model

| Entity | States | Allowed transitions | Invalid transition / recovery |
|---|---|---|---|
| Project | draft → discovering → ready → initialized → active → archived | Each forward transition requires prior acceptance; active may return to blocked/suspended | initialized without readiness; archived with active tasks. Restore from last valid manifest/checkpoint and review |
| Readiness gate | not-evaluated → blocked / needs-review / ready → stale | Re-evaluate after source commit/input change; ready is tied to commit | Any required evidence absent means cannot be ready; preserve reasons, fix evidence then rerun |
| Sprint | planned → approved → active → review → accepted → closed; active/review → blocked | PO authorizes plan/start; reviewer accepts; PO closes after merge/release criterion | Skip review or close with blocker. Reopen via new recorded decision; never erase history |
| Task | proposed → ready → in-progress → review → accepted; in-progress → blocked; review → rejected → in-progress | Assignee executes, reviewer accepts. Rejected returns with reason | Accepted without evidence/reviewer; recover by reverting to review/blocked with audit event |
| Evidence | proposed → validated / rejected → stale | Reviewer validates against criterion and commit | Evidence for different commit/source becomes stale; regenerate and relink |
| Checkpoint | draft → persisted → superseded | Persisted only after Git write/commit or explicitly labeled uncommitted local file | Never call chat summary “persisted”; restore last persisted version |
| Handoff | draft → ready → consumed | Ready needs destination agent/scope, commit, status and next step | Consume if branch/context mismatch => pause, verify and refresh handoff |
| Approval | requested → approved / denied / expired / revoked | Named approver, action/scope, budget, expiry | Approval does not transfer to a different action/scope; request again |

## Role permission matrix

Legend R read, W draft/local write, A approve/authorize, X execute. All platform enforcement must be checked separately.

| Role | Read project | Draft docs/plan | Accept evidence | Approve scope/budget/external action | Local implementation | External write/merge |
|---|---:|---:|---:|---:|---:|---:|
| Product Owner | R | W | A if designated | A | X only if configured | A and platform permission required |
| Architect / independent reviewer | R | W | A for architecture criteria | Recommend; not spend authority unless explicitly delegated | No | No unless separately delegated |
| Implementer | R | W | No self-acceptance | Request only | X within authorized scope | No |
| Reviewer | R | W/comments | A within assigned criteria | No spend authority | No | No |
| Tool/service/agent adapter | Narrow scoped input | No approval | No | No | X only by host policy | Only configured server scopes with user approval |
| Project contributor | Project paths per ACL | W in owned area | No | No | X per role policy | No by default |

No named AI product inherits rights by brand. Role assignment and host policy must both allow the action. A textual prompt/constitution is policy, not a filesystem/network security boundary. Deny by default when role, scope or current platform permission is unknown.

Recovery: on interruption, record last persisted commit and in-flight task; on corrupt state, preserve file, restore last known-good Git version and record incident; on stale handoff, re-read canonical docs; on expired approval, pause; on partial external action, inspect remote state before retry to avoid duplicates.
