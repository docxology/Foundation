"""Check Multiwell V2 custody against the original source and reviewed output trees."""

import hashlib
import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
AUTHORITY = "a18f7e04bbf17cea79b893c49aca849bc70059bf"
REVIEWED = "1e8ee407a65a5f406380d318403fee6750e390bf"
CORPUS = Path("experiments/lm_core/results/nursery_multiwell_append_recall_v2/governed-v2")


def blob(revision, relative):
    return subprocess.check_output(["git", "cat-file", "blob", f"{revision}:{relative}"], cwd=ROOT)


class MultiwellHistoryTests(unittest.TestCase):
    def test_reviewed_corpus_and_execution_sources_remain_bound(self):
        # These are two different snapshots. No historical code is executed.
        for name in ("result.json", "output-manifest.json", "COMPLETE.json", "EXPERIMENT_JOURNAL.md"):
            relative = CORPUS / name
            with self.subTest(output=name):
                self.assertEqual((ROOT / relative).read_bytes(), blob(REVIEWED, relative))

        result = json.loads(blob(REVIEWED, CORPUS / "result.json"))
        manifest = result["custody"]["source_manifest"]
        self.assertEqual(len(manifest), 17)
        for relative, digest in manifest.items():
            with self.subTest(source=relative):
                self.assertEqual(hashlib.sha256(blob(AUTHORITY, relative)).hexdigest(), digest)

        census = result["source_guards"]["structural_census"]
        self.assertEqual(len(census), 15)
        payload = (json.dumps(census, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()
        self.assertEqual(
            hashlib.sha256(payload).hexdigest(),
            "74e4e06a96f866d0e35ef4b956957b05e18fdd22a307cec423d889fe5cbfa985",
        )
