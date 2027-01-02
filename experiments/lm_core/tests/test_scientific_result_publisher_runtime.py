"""Runtime-boundary controls for the scientific result-publisher suite."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[3]
EXACT_WRAPPER = REPO_ROOT / "experiments/lm_core/run_exact_tooling.sh"
EXACT_TEST_RUNNER = REPO_ROOT / "ci/run_exact_publisher_unittest.py"


class ScientificResultPublisherRuntimeTests(unittest.TestCase):
    def test_hostile_runtime_identity_cannot_run_publisher_suite(self) -> None:
        probe = (
            "import runpy,sys;"
            "sys.executable=sys.argv[2];"
            "entry=runpy.run_path(sys.argv[1],run_name='publisher_runner_probe');"
            "raise SystemExit(entry['main']([]))"
        )
        completed = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-c",
                probe,
                str(EXACT_TEST_RUNNER),
                str(REPO_ROOT / "hostile-python"),
            ],
            cwd=REPO_ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(completed.returncode, 42, completed.stderr)
        self.assertIn("authenticated isolated CPython 3.15.3", completed.stderr)

    def test_selected_bootstrap_can_launch_nested_wrapper_without_path_python(self) -> None:
        probe = (
            "import subprocess,sys;"
            "assert sys.version_info[:3] == (3, 15, 3);"
            "assert sys.flags.isolated and sys.flags.dont_write_bytecode;"
            "assert sys.argv[2:] == ['two words', '--option'];"
            "subprocess.run([sys.argv[1], '-c', 'pass'], check=True)"
        )
        with tempfile.TemporaryDirectory() as directory:
            for command in ("bash", "dirname", "git"):
                executable = shutil.which(command)
                self.assertIsNotNone(executable, command)
                (Path(directory) / command).symlink_to(executable)
            completed = subprocess.run(
                [str(EXACT_WRAPPER), "-c", probe, str(EXACT_WRAPPER), "two words", "--option"],
                cwd=REPO_ROOT,
                env=os.environ | {
                    "FOUNDATION_TOOLING_BOOTSTRAP_PYTHON": sys.executable,
                    "PATH": directory,
                },
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_exact_publisher_suite(self) -> None:
        completed = subprocess.run(
            [str(EXACT_WRAPPER), str(EXACT_TEST_RUNNER)],
            cwd=REPO_ROOT,
            env=os.environ | {"FOUNDATION_TOOLING_BOOTSTRAP_PYTHON": sys.executable},
            check=False,
        )
        self.assertEqual(completed.returncode, 0)
