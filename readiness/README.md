# Readiness

Sprint 003 implements the local, read-only G0/G1/G2 evaluator in `src/specforge/readiness.py`. It consumes the versioned profile, Discovery brief, canonical Project Manifest, optional digest-bound evidence, and a project-owned exact-ID acceptance catalog when activity/risk requires it. Minimum controls are activity/risk-derived and cannot be disabled by a profile. Reports bind canonical input digests, policy identity and Git context. G3/G4/G5 remain unimplemented. The global `framework.yaml` readiness setting remains blocked.
