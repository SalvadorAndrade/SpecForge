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

`discover` returns `COMPLETE`, `NEEDS_INPUT`, or `INVALID`. `manifest validate` checks the canonical root schema and repository-local references; it reports `VALID` without implying readiness. Readiness evaluates G0/G1/G2. G3/G4/G5 explicitly report `BLOCKED` and `NOT_IMPLEMENTED`.

For evidence, `--evidence` accepts a JSON array such as:

```json
[{"path":"docs/architecture/project-manifest.md","purpose":"manifest contract","sha256":"<64 lowercase hex characters>","source_commit":"<full local commit ID>"}]
```

Missing digest, an uncommitted referenced file, mismatch, traversal or symlink escape cannot pass as verified evidence. `--as-of` accepts a timezone-qualified RFC 3339 timestamp for deterministic expiry tests; omission uses current UTC.

Exit codes: `0` completed or `READY`; `2` argparse usage error; `3` `NEEDS_REVIEW` or `NEEDS_INPUT`; `4` `STALE`; `5` `BLOCKED`; `6` invalid input or operational error. JSON reports are stable in shape and include check IDs and individual reasons.

Approval JSON is a declared record, never an identity credential or permission token. Readiness does not grant authority. In particular, an implementation profile with unauthenticated approval evidence returns `NEEDS_REVIEW`; deployment, publish and merge still require effective platform permissions.
