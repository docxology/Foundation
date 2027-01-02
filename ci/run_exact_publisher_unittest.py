#!/usr/bin/env python3
"""Run the publisher and numerical tests under the authenticated tooling runtime."""

from __future__ import annotations

import os
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
PUBLISHER_TEST_MODULES = (
    "experiments.lm_core.tests.test_scientific_result_publisher",
    "experiments.lm_core.tests.test_cue_v14_publisher_binding",
    "experiments.lm_core.tests.test_cue_association_frontier_route",
    "experiments.lm_core.tests.test_cue_association_rule_probe",
    "experiments.lm_core.nursery_multiwell_append_recall_v2.tests.test_multiwell_append_recall",
)


def _authenticated_runtime() -> bool:
    sys.path.insert(0, str(REPO_ROOT))
    try:
        from experiments.lm_core import exact_tooling

        root = exact_tooling.toolchain_root(REPO_ROOT)
        exact_tooling.authenticate_process(root)
        exact_tooling.verify_installed_numpy(root)
        return True
    except (OSError, exact_tooling.RuntimeIdentityError):
        return False
    finally:
        del sys.path[0]


def _iter_tests(suite: unittest.TestSuite):
    for value in suite:
        if isinstance(value, unittest.TestSuite):
            yield from _iter_tests(value)
        else:
            yield value


def _publisher_suite() -> unittest.TestSuite:
    if not PUBLISHER_TEST_MODULES or len(set(PUBLISHER_TEST_MODULES)) != len(PUBLISHER_TEST_MODULES):
        raise RuntimeError("exact publisher module configuration is empty or duplicated")
    suite = unittest.TestSuite()
    seen_ids: set[str] = set()
    for module in PUBLISHER_TEST_MODULES:
        loaded = unittest.defaultTestLoader.loadTestsFromName(module)
        cases = list(_iter_tests(loaded))
        if not cases:
            raise RuntimeError(f"no publisher tests discovered for {module}")
        for case in cases:
            test_id = case.id()
            # A loader _FailedTest is not coverage of the requested module.
            if case.__class__.__module__ != module or not test_id.startswith(module + "."):
                raise RuntimeError(f"unexpected or failed-loader publisher test: {test_id}")
            if test_id in seen_ids:
                raise RuntimeError(f"duplicate publisher test id: {test_id}")
            seen_ids.add(test_id)
        suite.addTests(cases)
    return suite


def main(argv: list[str]) -> int:
    if argv:
        raise SystemExit("run_exact_publisher_unittest.py takes no arguments")
    if not _authenticated_runtime():
        print(
            "FAIL: publisher tests require Foundation's authenticated isolated "
            "CPython 3.15.3 tooling wrapper",
            file=sys.stderr,
        )
        return 42
    # Nested wrapper calls can bootstrap with this authenticated interpreter.
    os.environ["FOUNDATION_TOOLING_BOOTSTRAP_PYTHON"] = sys.executable
    sys.path.insert(0, str(REPO_ROOT))
    try:
        suite = _publisher_suite()
    except RuntimeError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 42
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
