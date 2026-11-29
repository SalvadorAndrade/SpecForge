# Bootstrap CLI guide

Sprint 007 Bootstrap commands operate locally. `init`, catalog inspection, planning and validation do not write to the destination. `apply` is a separate local write and requires approval evidence bound to the current plan, project, operation and exact destination. Approval declarations do not prove identity or effective filesystem permission.

## Inspect the current catalogs

```sh
specforge bootstrap catalog validate --json
specforge bootstrap catalog list --json
```

Catalog state describes metadata quality. It does not approve a candidate or install it. Unknown rights, revisions, costs, security or compatibility remain under review.

## Create a profile and plan

Interactive wizard:

```sh
specforge init --json
```

Type `cancel`, `quit` or `q` at any prompt to stop without writing. The wizard reuses a complete Discovery answer when available; otherwise it asks for the missing Discovery fields. It requires explicit stack, starter, visual profile, feature, deployment, agent, skill, budget and destination inputs. A recommended choice maps only to a supported generation profile; unsupported catalog entries return `NEEDS_REVIEW`.

JSON profile:

```sh
specforge init --profile .specforge/bootstrap/profiles/example.json --json
specforge bootstrap plan --input .specforge/bootstrap/profiles/example.json --json
```

The profile is a preference and input record, not an approval. For reproducibility, `--profile` accepts an input stored within the authorized SpecForge checkout. The resulting plan identifies the exact destination and current input/catalog/policy digests. It never creates that destination.

## Validate and apply

Save the plan output to a project-local JSON file, then validate its current source digests:

```sh
specforge bootstrap validate --input .specforge/bootstrap/plans/example.json --json
```

Apply only after a separate, valid project-specific approval record exists:

```sh
specforge bootstrap apply \
  --input .specforge/bootstrap/plans/example.json \
  --approval .specforge/approvals/bootstrap-apply.json \
  --json
```

Changed profile, canonical Discovery/Manifest, policy, catalog, source bytes, destination or approval makes the plan stale or blocked. Apply never downloads or installs dependencies, executes imported code, activates MCP, creates infrastructure, configures a remote, or deploys.

## Current generated profiles and starter strategies

The repository-owned generators currently cover `python-local-automation` and `react-vite-typescript-minimal`. The external `external-starter-passthrough` profile requires a pinned, already available source and scoped source/import evidence. Its versioned `integration_strategy` is explicit:

* `ARCHIVE` copies reviewed source under `.specforge/upstream/<starter-id>`. The generated setup metadata and README identify that archived directory as the source/application root. This preserves source for bounded review; it does not integrate the app into the project root.
* `PROJECT_ROOT` is limited to a new absent destination. The pinned source becomes the actual application root, preserving its legitimate tree, README, package manifest, native lockfile, license and attribution. SpecForge governance is added only in planned reserved paths; onboarding and notices use `docs/specforge/`. Unsupported collisions block. No arbitrary merge into an existing app is supported.

The strategy is bound into the profile, plan digest, compatibility decision, approval and lockfile. Schema 1.0 profiles without the field retain Archive semantics; old plans are read-only and require explicit re-planning. No automatic migration occurs. Other catalog candidates remain metadata-only until a compatible generator and evidence are added. The bounded Saasy Archive empirical import is historical evidence in the [H007 report](sprint-007-h007-remediation-evidence.md); it does not imply Project Root validation or general source-download permission.

Generated React projects declare their package setup. `node_modules` is never copied or created, and no package manager runs. The generated Python local CLI has no external runtime dependency. Read the [generated-project guide](generated-project-guide.md) before interpreting the output.

The current React template declares React/React DOM as runtime dependencies; compatible `@types/react` and `@types/react-dom`, TypeScript, Vite and the React plugin are development dependencies. `typecheck` runs `tsc --noEmit`; `build` runs strict TypeScript project checks before Vite production output. Dependency installation remains a separate, explicit project operation.

## External starter screening

The importer applies a bounded source screen before plan output and again at apply. It blocks actual environment files, private keys, known token forms, literal/default credentials, unsupported sensitive syntax and unsafe paths. Example environment files are accepted only when every parsed value is empty, a recognized placeholder/reference, or an explicitly supported non-secret setting. Ambiguous values require exact project-scoped review; the filename alone is insufficient. Code declarations and references are distinguished from embedded values, but this does not prove the runtime authentication or secrets flow is secure. Finding text and CLI output redact matched values. A review binds to one source repository, pinned commit, confined path, file digest, finding category and disposition. High-confidence blocked findings cannot be waived. Details and observed limitations are in the [H007 report](sprint-007-h007-remediation-evidence.md).

On successful `specforge bootstrap apply --json`, `git.handoff_path` is a POSIX path relative to the generated project root. The Apply API normalizes this one known field; unsupported objects are not converted through a generic JSON fallback.
