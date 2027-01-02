"""Focused hostile tests for the seedless P2 cue-association rule probe."""

from __future__ import annotations

import ast
import copy
import json
from pathlib import Path
import sys
import time
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.lm_core.nursery_cue_association_rule_probe_v1 import model, runner


class CueAssociationRuleProbeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.linux_witness = sys.platform == "linux" and sys.version_info[:2] == (3, 15)
        cls.summary = runner.build_summary(
            deadline=time.monotonic() + runner.INTERNAL_WALL_SECONDS,
            tooling_witness=sys.version_info[:2] == (3, 15),
        )

    def test_activated_predecessor_and_cue_are_bound_directly(self) -> None:
        self.assertIs(model.predecessor.cue, model.cue)
        self.assertEqual(
            self.summary["predecessor_binding"],
            {
                "decision_sha256": runner.PREDECESSOR_DECISION_SHA256,
                "result_sha256": runner.PREDECESSOR_RESULT_SHA256,
            },
        )
        self.assertFalse(self.summary["scientific_credit"])

    def test_historical_replay_identity(self) -> None:
        raw = (ROOT / runner.RESULT_RELATIVE).read_bytes()
        self.assertEqual(
            runner.sha256_bytes(raw),
            "43fe4ad8d23869080b62b7a6ad342ca776fedae3fce31a80c6fdbed9a9c41ac1",
        )
        historical = json.loads(raw)["training_replay"]
        self.assertIs(historical["endpoint_replay_matches"], True)
        self.assertEqual(historical["baseline_association_sha256"], model.EXPECTED_BASELINE_DIGEST)
        self.assertEqual(
            tuple(row["transient_endpoint_sha256"] for row in historical["presentations"]),
            model.EXPECTED_ENDPOINT_DIGESTS,
        )

    def test_replay_fixtures_and_completed_label_control(self) -> None:
        replay = self.summary["training_replay"]
        expected_endpoints = model.EXPECTED_ENDPOINT_DIGESTS
        expected_baseline = model.EXPECTED_BASELINE_DIGEST
        if self.linux_witness:
            # Both Linux Python 3.12 / NumPy 2.3 and 3.15 / 2.6 reproduce
            # this first endpoint. Rowwise and per-cell complex128 updates
            # reproduce the same final matrix. Keep the historical rejection.
            expected_endpoints = (
                "d53039c9bfbf5e5e6249968514160789eadcf4bc88304992cf491c1213ddc52b",
                *model.EXPECTED_ENDPOINT_DIGESTS[1:],
            )
            expected_baseline = "62b206f46f93b6cd6e87534e76a34d39880f50852705f8e293efc5b88160f57d"
            self.assertIs(replay["endpoint_replay_matches"], False)
            self.assertEqual(self.summary["terminal_token"], "P2_RULE_ENDPOINT_REPLAY_MISMATCH")
        else:
            self.assertIs(replay["endpoint_replay_matches"], True)
        self.assertEqual(replay["baseline_association_sha256"], expected_baseline)
        self.assertEqual(
            tuple(row["transient_endpoint_sha256"] for row in replay["presentations"]),
            expected_endpoints,
        )
        original = json.loads((ROOT / runner.RESULT_RELATIVE).read_bytes())["training_replay"]
        for live, recorded in zip(replay["presentations"], original["presentations"], strict=True):
            self.assertIs(live["completed_endpoint"]["endpoint_pass"], True)
            self.assertEqual(live["completed_endpoint"], recorded["completed_endpoint"])
            self.assertEqual(live["completed_endpoint_sha256"], recorded["completed_endpoint_sha256"])

    def test_literal_running_mean_and_nlms_updates(self) -> None:
        state = model.cue.wrap(
            model.cue.harmonic_state(1)
            + np.linspace(-0.12, 0.13, model.cue.N, dtype=np.float64)
        )
        association = np.full(
            (model.cue.N_OUTPUT, model.cue.N_SOURCE),
            0.03 + 0.02j,
            dtype=np.complex128,
        )
        mean, _mean_residual = model.update_rule("TRM", association, state, 3)
        expected_mean = association + (model.observation(state) - association) / 3.0
        np.testing.assert_array_equal(mean, expected_mean)

        nlms, residual = model.update_rule("TNLMS", association, state, 3)
        source, output = model.phasors(state)
        expected_nlms = association + np.outer(
            output - association @ source / 7.0, np.conj(source)
        )
        np.testing.assert_array_equal(nlms, expected_nlms)
        self.assertLessEqual(residual, model.ALGEBRA_TOLERANCE)
        np.testing.assert_allclose(nlms @ source / 7.0, output, atol=1e-12, rtol=0.0)

    def test_all_rules_emit_update_regressions_maps_and_transport(self) -> None:
        receipts = self.summary["rule_receipts"]
        self.assertEqual(set(receipts), set(model.RULE_NAMES))
        for rule in model.RULE_NAMES:
            with self.subTest(rule=rule):
                receipt = receipts[rule]
                self.assertEqual(len(receipt["updates"]), 8)
                self.assertEqual(len(receipt["final_response_by_target"]), 2)
                self.assertGreaterEqual(receipt["max_prior_response_regression"], 0.0)
                self.assertEqual(len(receipt["map"]["targets"]), 2)
                self.assertIs(type(receipt["transport_pass"]), bool)
                self.assertIs(type(receipt["rule_pass"]), bool)
        self.assertEqual(len(self.summary["dynamics_cells"]), 12)
        self.assertEqual(
            {row["field"] for row in self.summary["dynamics_cells"]},
            set(model.FIELD_NAMES),
        )

    def test_classifier_first_true_order(self) -> None:
        base = {
            "baseline_failure_reproduced": True,
            "completion_label_control_pass": True,
            "endpoint_replay_matches": True,
            "ideal_control_pass": True,
            "probe_valid": True,
            "rule_pass": {"TRM": False, "CRM": True, "TNLMS": False, "CNLMS": True},
            "zero_control_pass": True,
        }
        cases = (
            ({"probe_valid": False}, model.TERMINAL_TOKENS[0]),
            ({"endpoint_replay_matches": False}, model.TERMINAL_TOKENS[1]),
            ({"zero_control_pass": False}, model.TERMINAL_TOKENS[2]),
            ({"ideal_control_pass": False}, model.TERMINAL_TOKENS[3]),
            ({"completion_label_control_pass": False}, model.TERMINAL_TOKENS[4]),
            ({"rule_pass": {"TRM": True, "CRM": True, "TNLMS": True, "CNLMS": True}}, model.TERMINAL_TOKENS[5]),
            ({"rule_pass": {"TRM": False, "CRM": True, "TNLMS": False, "CNLMS": False}}, model.TERMINAL_TOKENS[6]),
            ({"rule_pass": {"TRM": False, "CRM": False, "TNLMS": False, "CNLMS": False}}, model.TERMINAL_TOKENS[7]),
            ({}, model.TERMINAL_TOKENS[8]),
            ({"rule_pass": {"TRM": False, "CRM": False, "TNLMS": True, "CNLMS": True}}, model.TERMINAL_TOKENS[9]),
            ({"rule_pass": {"TRM": False, "CRM": True, "TNLMS": True, "CNLMS": True}}, model.TERMINAL_TOKENS[10]),
            ({"rule_pass": {"TRM": False, "CRM": False, "TNLMS": False, "CNLMS": True}}, model.TERMINAL_TOKENS[11]),
        )
        for changes, expected in cases:
            fixture = copy.deepcopy(base)
            fixture.update(changes)
            with self.subTest(expected=expected):
                self.assertEqual(model.classifier(fixture), expected)

    def test_source_has_no_rng_or_scientific_seed_call(self) -> None:
        source = (ROOT / runner.PACKAGE_RELATIVE / "model.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        forbidden = {
            "pair_perturbation",
            "rng_for",
            "scientific_seed_values",
            "stable_seed",
        }
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
        self.assertFalse(
            any(
                isinstance(node.func, ast.Attribute) and node.func.attr in forbidden
                for node in calls
            )
        )
        self.assertNotIn("np.random", source)
        self.assertEqual(self.summary["configuration"]["rng_calls"], 0)
        self.assertTrue(self.summary["configuration"]["zero_perturbation"])
        self.assertEqual(
            self.summary["terminal_token"],
            model.classifier(self.summary["classification_inputs"]),
        )


if __name__ == "__main__":
    unittest.main()
