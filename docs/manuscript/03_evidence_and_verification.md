# Evidence classes and verification

Foundation distinguishes formal, empirical, imported, and frontier claims. Lean
proofs are checked against the pinned toolchain and Mathlib dependency; the
project README records that the compiled registry contains 3,637
machine-checked proofs out of 3,638 entries, with one imported value explicitly
marked as assumed in `Foundation/Rung1_EM_2D/Critical.lean`, no `sorry`
placeholders reported by the audit, and axioms restricted to the allowlist in
`AXIOM_ALLOWLIST.txt`.

Verification surfaces include:

- **Lean and registry checks**: the existing `foundation-ci.yml` workflow routes
  affected verification tracks and runs `ci/verify_tracks.py`, `ci/check.sh`,
  generated-purity checks, and negative controls. These require the pinned Lean
  toolchain, Mathlib cache acquisition, and the cert Python environment.
- **Experiment and documentation checks**: `scripts/experiments.py --check`,
  `ci/verify_docs.py`, and repository unit tests validate navigation, index
  consistency, and review tooling.
- **Standard compliance checks**: `run.sh` and
  `.github/workflows/compliance.yml` validate version alignment, generated API
  index freshness, manuscript sources, and fast Python tests.

These are different evidence classes. A passing lightweight standard check does
not establish that the full Lean build ran, nor does it create new scientific
evidence. See `docs/verification.md` for exact commands and prerequisites.
