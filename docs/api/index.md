# API and interface index — Foundation

> Generated deterministically by `scripts/build_api_docs.py --write`.
> Verify freshness with `python3 scripts/build_api_docs.py --check`.
> Interface paths are relative to the repository root.

## Executable control-plane entry points

| Interface | Path | Summary |
| --- | --- | --- |
| `foundationctl` | [`foundationctl`](../../foundationctl) | Foundation research-program control plane. |
| `governancectl` | [`governancectl`](../../governancectl) | Thin executable for the versioned governance v3 closure transaction. |
| `researchctl` | [`researchctl`](../../researchctl) | Thin entry point for the bounded research coordinator and inert intake. |
| `foundation-hermes-adapter` | [`foundation-hermes-adapter`](../../foundation-hermes-adapter) | Thin entry point for the Foundation-side Hermes adapter contract. |

## Python scripts

| Interface | Path | Summary |
| --- | --- | --- |
| `scripts/check_versioning.py` | [`check_versioning.py`](../../scripts/check_versioning.py) | Check version consistency across pyproject.toml, package __version__, CITATION.cff and CHANGELOG.md. |
| `scripts/experiments.py` | [`experiments.py`](../../scripts/experiments.py) | Read-only discovery across the tracked experiment tree, using only Git and Python. |
| `scripts/lean_mutation_test.py` | [`lean_mutation_test.py`](../../scripts/lean_mutation_test.py) | Lance Mutation Test for Module 62 (`Foundation.Rung2_Matter_3D.UnifiedPhysicsInterface`) |
| `scripts/render_manuscript.py` | [`render_manuscript.py`](../../scripts/render_manuscript.py) | Validate, render, and verify docs/manuscript/ offline with a deterministic manifest. |

## Continuous-integration and verification tools

| Interface | Path | Summary |
| --- | --- | --- |
| `ci/check_math_views.py` | [`check_math_views.py`](../../ci/check_math_views.py) | Check the compiled library and generated reports inside a verified Lake environment. |
| `ci/install_exact_tooling.py` | [`install_exact_tooling.py`](../../ci/install_exact_tooling.py) | Provision the locked Foundation tooling runtime. |
| `ci/lean_cache.py` | [`lean_cache.py`](../../ci/lean_cache.py) | Acquire and verify the pinned Mathlib cache without implicit network access. |
| `ci/multiwell_v2_numeric_witness.py` | [`multiwell_v2_numeric_witness.py`](../../ci/multiwell_v2_numeric_witness.py) | Exact CI witnesses for the Multiwell V2 structural census. |
| `ci/review_gate.py` | [`review_gate.py`](../../ci/review_gate.py) | Single-use, detached review certification and guarded main cutover. |
| `ci/review_smoke.py` | [`review_smoke.py`](../../ci/review_smoke.py) | Cheap certification prerequisites. No Lean build, review lock or fuse. |
| `ci/run_exact_publisher_unittest.py` | [`run_exact_publisher_unittest.py`](../../ci/run_exact_publisher_unittest.py) | Run the publisher and numerical tests under the authenticated tooling runtime. |
| `ci/run_living_mind_unittest.py` | [`run_living_mind_unittest.py`](../../ci/run_living_mind_unittest.py) | Run ordinary Living Mind tests and delegate the exact numerical suites. |
| `ci/verify_docs.py` | [`verify_docs.py`](../../ci/verify_docs.py) | Offline checks for the public guides and research navigation. |
| `ci/verify_tracks.py` | [`verify_tracks.py`](../../ci/verify_tracks.py) | Ordinary change checks. Integration still requires the independent review gate. |

## Fast Python test modules

| Test module | Path | Summary |
| --- | --- | --- |
| `tests/test_exact_tooling.py` | [`test_exact_tooling.py`](../../tests/test_exact_tooling.py) | Offline checks for the authenticated Foundation tooling runtime. |
| `tests/test_experiment_discovery.py` | [`test_experiment_discovery.py`](../../tests/test_experiment_discovery.py) | Check the experiment index without invoking any research workload. |
| `tests/test_foundationctl.py` | [`test_foundationctl.py`](../../tests/test_foundationctl.py) | Python module |
| `tests/test_foundationctl_integration.py` | [`test_foundationctl_integration.py`](../../tests/test_foundationctl_integration.py) | Python module |
| `tests/test_foundationctl_negative_probe.py` | [`test_foundationctl_negative_probe.py`](../../tests/test_foundationctl_negative_probe.py) | Check the shared shell probe's exit status and cleanup without a Lean installation. |
| `tests/test_multiwell_history.py` | [`test_multiwell_history.py`](../../tests/test_multiwell_history.py) | Check Multiwell V2 custody against the original source and reviewed output trees. |
| `tests/test_repository_standard.py` | [`test_repository_standard.py`](../../tests/test_repository_standard.py) | Deterministic public-repository standard checks for Foundation. |
| `tests/test_research_map.py` | [`test_research_map.py`](../../tests/test_research_map.py) | Check the public navigation against the Git index, including exact path case. |
| `tests/test_scoped_review.py` | [`test_scoped_review.py`](../../tests/test_scoped_review.py) | Exercise real Git diffs, preflight, fuse, detached review and CAS on disposable repos. |
| `tests/test_verify_tracks.py` | [`test_verify_tracks.py`](../../tests/test_verify_tracks.py) | Fast routing tests, independent of Lake, the publisher runtime and review state. |

## Lean 4 library

- Library root: [`Foundation.lean`](../../Foundation.lean)
- Build/dependency pins: [`lakefile.toml`](../../lakefile.toml), [`lake-manifest.json`](../../lake-manifest.json), [`lean-toolchain`](../../lean-toolchain)
- Lean source modules under `Foundation/`: 616 files
- Domain directories: [`Rung0_Substrate`](../../Foundation/Rung0_Substrate), [`Rung1_EM_2D`](../../Foundation/Rung1_EM_2D), [`Rung2_Matter_3D`](../../Foundation/Rung2_Matter_3D), [`Rung3_Biology`](../../Foundation/Rung3_Biology), [`Upstream`](../../Foundation/Upstream)
- Lean tooling modules: [`Tools/GenViews.lean`](../../Tools/GenViews.lean), [`Tools/OpaqueDefinitionAudit.lean`](../../Tools/OpaqueDefinitionAudit.lean)

## Generated declaration registry

- [`generated/registry.yaml`](../../generated/registry.yaml) — compiled declaration registry (`node_count: 3638`, proven: 3637, assumed: 1)
- Related generated views: [`generated/program_status.md`](../../generated/program_status.md), [`generated/BRIDGE_AUDIT.md`](../../generated/BRIDGE_AUDIT.md), [`generated/program_graph.json`](../../generated/program_graph.json)

## Manuscript and documentation contracts

- Manuscript config: [`docs/manuscript/config.yaml`](../manuscript/config.yaml)
- Documentation index: [`docs/documentation-index.md`](../documentation-index.md)
- Verification commands: [`docs/verification.md`](../verification.md)
- Experiment registry search: [`experiments/README.md`](../../experiments/README.md)
