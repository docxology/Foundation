# Verification — Foundation

Run the lightweight deterministic checks from a clean checkout at the repository root.
Python 3.11+ is required. Standard scripts use PyYAML (`pyyaml>=6.0`, declared in
the `standard` optional-dependencies group of `pyproject.toml`).

## Lightweight standard checks

```bash
PYTHON=python3 ./run.sh
```

Equivalently, run each check directly:

```bash
python3 scripts/check_versioning.py --root .
python3 scripts/build_api_docs.py --check
python3 scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
python3 scripts/render_manuscript.py --root . --check
python3 -B -m unittest tests/test_repository_standard.py tests/test_verify_tracks.py tests/test_scoped_review.py
```

| Surface | Verified by | What it proves |
| --- | --- | --- |
| Version metadata | `scripts/check_versioning.py --root .` | `0.1.0-draft` agrees across `pyproject.toml`, `CITATION.cff`, and newest `CHANGELOG.md` heading |
| API index | `scripts/build_api_docs.py --check` | `docs/api/index.md` matches deterministic generator output from repository entries |
| Manuscript sources | `scripts/render_manuscript.py --validate-only`, render md/html, `--check` | ordered manuscript files exist, contain no unresolved placeholders, and match the deterministic render manifest |
| Standard repository contract | `unittest tests/test_repository_standard.py` | metadata, version alignment, manuscript/API/docs links, registry count consistency, and no workstation paths in standard docs |
| Verification routing and review gate | `unittest tests/test_verify_tracks.py tests/test_scoped_review.py` | existing fast routing and detached-review smoke tests independent of Lake |

Rendered manuscript output is written to the ignored `output/manuscript/` directory
and is never committed or published by these checks.

## Existing documentation and experiment checks

```bash
python3 -I -S scripts/experiments.py --check
python3 -I -S scripts/experiments.py --search EXP-LP-099
python3 -B ci/verify_docs.py organization
```

These check the experiment index/navigation and public guide links without running
experiments or invoking a Lean build.

## Full Lean and research gates (heavy prerequisites)

The existing `foundation-ci.yml` workflow runs the project's full gates on GitHub
Actions. Full verification needs network access to install Lean/Mathlib:

- Elan-managed Lean toolchain pinned by `lean-toolchain` (`leanprover/lean4:v4.31.0-rc1`)
- pinned Mathlib cache acquisition (`python3 ci/lean_cache.py acquire`)
- Python with NumPy/SciPy from `certs/requirements-certs.txt` for integration checks

Commands from `CONTRIBUTING.md`:

```bash
elan toolchain install "$(cat lean-toolchain)"
python3 ci/lean_cache.py acquire
python3 -I -S ci/verify_tracks.py --track math
bash ci/check.sh
```

The full Lean/Mathlib build and integration gate are intentionally not part of the
lightweight standard job; they remain in the existing `foundation-ci` workflow and
require the prerequisites above. Standard compliance adoption did not alter the
Lean library, `generated/registry.yaml`, experiments, or research records.
