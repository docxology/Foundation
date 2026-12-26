# API and interface reference — Foundation

Foundation is a Lean-language proof repository plus standard-library Python
control-plane and verification tools. This directory indexes the real public
interfaces and generated registry surfaces.

- [index.md](index.md) — generated interface index (reproducible via
  `python3 scripts/build_api_docs.py --check`)
- Lean library root: `Foundation.lean`, `lakefile.toml`, `lake-manifest.json`,
  `lean-toolchain`
- Executable control-plane entry points at repository root: `foundationctl`,
  `governancectl`, `researchctl`, `foundation-hermes-adapter`
- Python tools: `scripts/experiments.py`, `ci/verify_tracks.py`,
  `ci/verify_docs.py`, `ci/lean_cache.py`, `ci/review_gate.py`
- Generated declaration registry: `generated/registry.yaml`

Do not hand-edit `docs/api/index.md`; regenerate it with
`python3 scripts/build_api_docs.py --write` and verify with `--check`.
