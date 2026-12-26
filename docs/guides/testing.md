# Testing Foundation

Foundation has two tiers of verification:

1. **Lightweight deterministic Python checks** (run in the standard compliance
   workflow and locally with `./run.sh`): metadata/version alignment, generated
   API index freshness, manuscript validation/render manifest, link checks, and
   the fast Python unit tests `tests/test_repository_standard.py`,
   `tests/test_verify_tracks.py`, and `tests/test_scoped_review.py`.
2. **Full Lean/Mathlib and integration gates** (existing `foundation-ci.yml`):
   selected verification tracks via `ci/verify_tracks.py`, compiler and generated
   purity checks via `bash ci/check.sh`, and negative controls. These require
   Elan with the pinned `lean-toolchain`, network access to acquire the pinned
   Mathlib cache, and Python with NumPy/SciPy from `certs/requirements-certs.txt`.

Run individual lightweight tests directly:

```bash
python3 -B -m unittest tests/test_repository_standard.py -v
python3 -B -m unittest tests/test_verify_tracks.py tests/test_scoped_review.py -v
```

Do not claim the full Lean build ran locally unless the Elan/Mathlib prerequisites
and `ci/verify_tracks.py --track math` (or the full `foundation-ci` integration
track) actually completed. See [verification.md](../verification.md).
