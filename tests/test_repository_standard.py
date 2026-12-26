"""Deterministic public-repository standard checks for Foundation.

These tests exercise real tracked files and generated contracts without invoking
Lean or research workloads. Full Lean prerequisites are documented in
docs/verification.md and run in the existing foundation-ci workflow.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0-draft"
PLACEHOLDER = re.compile(r"\{\{[^{}]+\}\}|<<[A-Z][A-Z0-9_]+>>")


def _manuscript_files() -> list[str]:
    text = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    lines = text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == "files:") + 1
    except StopIteration:
        return []
    files = []
    for line in lines[start:]:
        if not line.strip():
            continue
        if line.startswith("  - "):
            files.append(line[4:].strip().strip('"'))
        elif not line.startswith(" "):
            break
    return files


class RepositoryStandardTests(unittest.TestCase):
    def test_version_alignment(self) -> None:
        data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(data["project"]["version"], VERSION)
        citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        match = re.search(r'^version:\s*["\']?([^"\'\s#]+)', citation, re.MULTILINE)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), VERSION)
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        headings = [
            m.group(1).strip()
            for m in re.finditer(r"^##\s+\[?([^\]\s]+)\]?", changelog, re.MULTILINE)
            if m.group(1).strip().lower() != "unreleased"
        ]
        self.assertEqual(headings[:1], [VERSION])
        manuscript = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
        self.assertIn('version: "0.1.0-draft"', manuscript)

    def test_required_metadata_and_license(self) -> None:
        for rel in [
            "README.md",
            "LICENSE",
            "CITATION.cff",
            "CHANGELOG.md",
            "AGENTS.md",
            "CONTRIBUTING.md",
            "pyproject.toml",
            "docs/README.md",
            "docs/documentation-index.md",
            "docs/repository-standard.md",
            "docs/verification.md",
            "docs/manuscript/README.md",
            "docs/manuscript/config.yaml",
            "docs/manuscript/references.bib",
            "docs/api/README.md",
            "docs/api/index.md",
        ]:
            path = ROOT / rel
            self.assertTrue(path.is_file() and path.stat().st_size > 0, rel)
        citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        for field in ("title:", "authors:", "license:", "repository-code:", "version:"):
            self.assertIn(field, citation)
        license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        for token in ("Apache-2.0", "CC-BY-4.0", "AGPL-3.0-only"):
            self.assertIn(token, license_text)

    def test_manuscript_sources_are_present_and_placeholder_free(self) -> None:
        files = _manuscript_files()
        self.assertEqual(
            files,
            [
                "00_abstract.md",
                "01_introduction.md",
                "02_methods.md",
                "03_evidence_and_verification.md",
                "04_limits.md",
                "99_references.md",
            ],
        )
        base = ROOT / "docs" / "manuscript"
        for name in files:
            path = (base / name).resolve()
            self.assertTrue(path.is_file(), name)
            self.assertTrue(path.is_relative_to(base.resolve()), name)
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.strip(), name)
            self.assertIsNone(PLACEHOLDER.search(text), name)
        bib = (base / "references.bib").read_text(encoding="utf-8")
        self.assertIn("@inproceedings{lean4", bib)
        self.assertIn("@misc{foundation_repo", bib)

    def test_standard_docs_links_resolve_without_workstation_paths(self) -> None:
        docs = [
            ROOT / "docs" / "documentation-index.md",
            ROOT / "docs" / "verification.md",
            ROOT / "docs" / "api" / "README.md",
            ROOT / "docs" / "api" / "index.md",
            ROOT / "docs" / "manuscript" / "README.md",
            *sorted((ROOT / "docs" / "guides").glob("*.md")),
        ]
        for doc in docs:
            text = doc.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"/Users/[^/\s]+/|/home/[^/\s]+/", str(doc))
            for raw in re.findall(r"\]\(([^)\s]+)\)", text):
                link = urlsplit(raw)
                if link.scheme or link.netloc or not link.path:
                    continue
                target = (doc.parent / unquote(link.path)).resolve()
                self.assertTrue(target.exists(), f"{doc.relative_to(ROOT)} -> {raw}")

    def test_generated_api_index_is_current(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_api_docs.py"), "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_registry_inventory_matches_readme_counts(self) -> None:
        registry = (ROOT / "generated" / "registry.yaml").read_text(encoding="utf-8")
        node_match = re.search(r"^node_count:\s*(\d+)$", registry, re.MULTILINE)
        self.assertIsNotNone(node_match)
        total = int(node_match.group(1))
        kinds = re.findall(r"^    kind: (\S+)$", registry, re.MULTILINE)
        self.assertEqual(len(kinds), total)
        self.assertLessEqual(set(kinds), {"proven", "assumed"})
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        proofs = kinds.count("proven")
        for label, count in (("machine-checked proofs", proofs), ("entries", total)):
            for number in re.findall(r"\b([0-9][0-9,]*) " + label + r"\b", readme):
                self.assertEqual(int(number.replace(",", "")), count)


if __name__ == "__main__":
    unittest.main()
