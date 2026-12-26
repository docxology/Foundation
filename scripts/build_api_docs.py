#!/usr/bin/env python3
"""Generate and check docs/api/index.md from Foundation's real repository interfaces."""
from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "docs" / "api" / "index.md"


def _summary(path: Path) -> str:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except (SyntaxError, OSError):
        return "Python script"
    doc = ast.get_docstring(tree)
    if doc:
        return doc.strip().splitlines()[0].strip()
    return "Python module"


def _rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def generate() -> str:
    lines = [
        "# API and interface index — Foundation",
        "",
        "> Generated deterministically by `scripts/build_api_docs.py --write`.",
        "> Verify freshness with `python3 scripts/build_api_docs.py --check`.",
        "> Interface paths are relative to the repository root.",
        "",
        "## Executable control-plane entry points",
        "",
        "| Interface | Path | Summary |",
        "| --- | --- | --- |",
    ]
    for name in ["foundationctl", "governancectl", "researchctl", "foundation-hermes-adapter"]:
        path = ROOT / name
        if not path.is_file():
            continue
        lines.append(f"| `{name}` | [`{name}`](../../{name}) | {_summary(path)} |")

    lines += ["", "## Python scripts", "", "| Interface | Path | Summary |", "| --- | --- | --- |"]
    for path in sorted((ROOT / "scripts").glob("*.py")):
        if path.name == "build_api_docs.py":
            continue
        rel = _rel(path)
        lines.append(f"| `{rel}` | [`{path.name}`](../../{rel}) | {_summary(path)} |")

    lines += ["", "## Continuous-integration and verification tools", "", "| Interface | Path | Summary |", "| --- | --- | --- |"]
    for path in sorted((ROOT / "ci").glob("*.py")):
        rel = _rel(path)
        lines.append(f"| `{rel}` | [`{path.name}`](../../{rel}) | {_summary(path)} |")

    lines += ["", "## Fast Python test modules", "", "| Test module | Path | Summary |", "| --- | --- | --- |"]
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        rel = _rel(path)
        lines.append(f"| `{rel}` | [`{path.name}`](../../{rel}) | {_summary(path)} |")

    lean_dirs = sorted(p.name for p in (ROOT / "Foundation").iterdir() if p.is_dir())
    lean_files = sorted((ROOT / "Foundation").rglob("*.lean"))
    lines += [
        "",
        "## Lean 4 library",
        "",
        "- Library root: [`Foundation.lean`](../../Foundation.lean)",
        "- Build/dependency pins: [`lakefile.toml`](../../lakefile.toml), "
        "[`lake-manifest.json`](../../lake-manifest.json), [`lean-toolchain`](../../lean-toolchain)",
        f"- Lean source modules under `Foundation/`: {len(lean_files)} files",
        "- Domain directories: " + ", ".join(f"[`{d}`](../../Foundation/{d})" for d in lean_dirs),
        "- Lean tooling modules: [`Tools/GenViews.lean`](../../Tools/GenViews.lean), "
        "[`Tools/OpaqueDefinitionAudit.lean`](../../Tools/OpaqueDefinitionAudit.lean)",
    ]

    registry = ROOT / "generated" / "registry.yaml"
    if registry.is_file():
        text = registry.read_text(encoding="utf-8")
        node_match = re.search(r"^node_count:\s*(\d+)", text, re.M)
        node_count = node_match.group(1) if node_match else "unknown"
        proven = len(re.findall(r"^    kind: proven$", text, re.M))
        assumed = len(re.findall(r"^    kind: assumed$", text, re.M))
        lines += [
            "",
            "## Generated declaration registry",
            "",
            "- [`generated/registry.yaml`](../../generated/registry.yaml) — compiled declaration registry "
            f"(`node_count: {node_count}`, proven: {proven}, assumed: {assumed})",
            "- Related generated views: [`generated/program_status.md`](../../generated/program_status.md), "
            "[`generated/BRIDGE_AUDIT.md`](../../generated/BRIDGE_AUDIT.md), "
            "[`generated/program_graph.json`](../../generated/program_graph.json)",
        ]
    lines += [
        "",
        "## Manuscript and documentation contracts",
        "",
        "- Manuscript config: [`docs/manuscript/config.yaml`](../manuscript/config.yaml)",
        "- Documentation index: [`docs/documentation-index.md`](../documentation-index.md)",
        "- Verification commands: [`docs/verification.md`](../verification.md)",
        "- Experiment registry search: [`experiments/README.md`](../../experiments/README.md)",
        "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    content = generate()
    if args.check:
        if not INDEX.is_file() or INDEX.read_text(encoding="utf-8") != content:
            print("docs/api/index.md is stale; run python3 scripts/build_api_docs.py --write", file=sys.stderr)
            return 1
        print("docs/api/index.md is current")
        return 0
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(content, encoding="utf-8")
    print(f"wrote {INDEX.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
