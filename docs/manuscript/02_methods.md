# Methods and repository structure

Foundation separates formal mathematics, experimental evidence, governance, and
tooling:

- `Foundation/` and `Foundation.lean` contain the Lean 4 library, with toolchain
  and dependency pins in `lakefile.toml`, `lake-manifest.json`, and
  `lean-toolchain`.
- `generated/registry.yaml` records the compiled declaration registry used by
  verification and navigation views (`generated/program_status.md`,
  `generated/BRIDGE_AUDIT.md`, and related generated artifacts).
- `experiments/` holds the experiment record and searchable registry; the README
  explains how to search it with `scripts/experiments.py` without running
  experiments.
- `docs/` contains the detailed research, architecture, governance, and review
  documentation indexed by `docs/INDEX.md`.
- `ci/verify_tracks.py`, `ci/check.sh`, `foundationctl`, `governancectl`, and
  `researchctl` provide verification routing, control-plane, and research
  coordination interfaces.

Method claims are backed by the existing sources and receipts referenced from the
README and docs index. The standard manuscript's own validation commands are in
`docs/verification.md`; lightweight checks do not replace the full Lean build.
