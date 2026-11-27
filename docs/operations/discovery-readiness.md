# Discovery and Readiness — local CLI

Run from the SpecForge repository with the existing Python 3.12+ environment. All commands are local and read-only; they do not persist a manifest, approve choices, switch branches, or modify `framework.yaml`.

## Commands

```sh
python -m specforge discover --input examples/discovery/brief.incomplete.json --json
python -m specforge discover --input examples/discovery/brief.sufficient.json --profile examples/readiness/profile.automation-local-read.json --json
python -m specforge manifest validate --input examples/manifests/project.valid.json --json
python -m specforge readiness evaluate --gate G0 --profile examples/readiness/profile.automation-local-read.json --discovery examples/discovery/brief.sufficient.json --json
python -m specforge readiness evaluate --gate G1 --profile examples/readiness/profile.automation-local-read.json --discovery examples/discovery/brief.sufficient.json --manifest examples/manifests/project.valid.json --json
python -m specforge readiness evaluate --gate G2 --profile examples/readiness/profile.automation-local-read.json --discovery examples/discovery/brief.sufficient.json --manifest examples/manifests/project.valid.json --json
python -m specforge readiness evaluate --gate G3 --profile examples/readiness/profile.automation-local-read.json --json
```

For an implementation or other activity whose minimum requires acceptance references, add `--acceptance-catalog <repository-relative-json>`. Its format is defined by [acceptance-catalog.schema.json](../../src/specforge/schemas/acceptance-catalog.schema.json). Catalog project identity must match the evaluated project and repository; required criterion IDs resolve exactly from `criteria[].id`, and each criterion has explicit applicability plus confined digest-bound evidence. This checks traceability only; it does not assess whether the criterion was satisfied. A project-declared `not_applicable` result stays `NEEDS_REVIEW` until applicability is independently reviewed.

`discover` returns `COMPLETE`, `NEEDS_INPUT`, or `INVALID`. `manifest validate` checks the canonical root schema and repository-local references; it reports `VALID` without implying readiness. Readiness evaluates G0/G1/G2. G3/G4/G5 explicitly report `BLOCKED` and `NOT_IMPLEMENTED`.

For evidence, `--evidence` accepts a JSON array such as:

```json
[{"path":"docs/architecture/project-manifest.md","purpose":"manifest contract","sha256":"<64 lowercase hex characters>","source_commit":"<full local commit ID>"}]
```

Missing digest, an uncommitted referenced file, mismatch, traversal or symlink escape cannot pass as verified evidence. When `source_commit` is supplied, the evaluator checks that commit exists, is an ancestor of the inspected HEAD, contains the path, and that the blob bytes there match the declared digest. It also checks current file bytes. `--as-of` accepts a timezone-qualified RFC 3339 timestamp for deterministic expiry tests; omission uses current UTC.

Exit codes: `0` completed or `READY`; `2` argparse usage error; `3` `NEEDS_REVIEW` or `NEEDS_INPUT`; `4` `STALE`; `5` `BLOCKED`; `6` invalid input or operational error. JSON reports are stable in shape and include check IDs and individual reasons. Readiness reports bind repository/project, branch and context commit, canonical input SHA-256 digests, policy ID/version, evidence refs and evaluation time. Compare `input_fingerprint` before treating a stored report as evidence for the same inputs; a new evaluation computes a new report and nothing is persisted automatically.

Approval JSON is a declared record, never an identity credential or permission token. Readiness does not grant authority. Mandatory activity/risk controls cannot be disabled by profile booleans; profiles can add controls only where applicable. An implementation profile with an unauthenticated scope declaration returns `NEEDS_REVIEW`; deployment, publish and merge require a valid declaration and still return review for effective platform permissions. Deployment is not required for local read, implementation, publish or merge unless a separate applicable operation is evaluated. Invalid JSON inputs return structured blocked/invalid reports rather than readiness results.
