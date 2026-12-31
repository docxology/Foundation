"""Check the shared shell probe's exit status and cleanup without a Lean installation."""

import subprocess
import tempfile
import unittest
from pathlib import Path


PROBE = Path(__file__).resolve().parents[1] / "ci" / "negative_probe.sh"


class NegativeProbeExitTests(unittest.TestCase):
    def test_injected_build_failure_preserves_status_and_removes_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "Foundation").mkdir()
            umbrella = repo / "Foundation.lean"
            original = b"import Foundation.Meta\n"
            umbrella.write_bytes(original)
            # Fail the injected build only. The clean rebuild must still succeed.
            command = """
                set -euo pipefail
                source "$1"
                FOUNDATION_LEAN_BUILD_MODE=forensic-rebuild
                lake() {
                    if [[ -f Foundation/Injected.lean ]]; then return 7; fi
                }
                run_negative_probe Injected unused unused <<< 'import Foundation.Meta'
            """
            run = subprocess.run(
                ["bash", "-c", command, "test", str(PROBE)],
                cwd=repo, capture_output=True, text=True, timeout=15,
            )
            self.assertEqual(run.returncode, 7, run)
            self.assertEqual(umbrella.read_bytes(), original)
            self.assertFalse(list(repo.glob("Foundation.lean.*.bak")))
            self.assertFalse(list((repo / "Foundation").iterdir()))
