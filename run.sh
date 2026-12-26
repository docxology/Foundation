#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
"$PYTHON" scripts/check_versioning.py --root .
"$PYTHON" scripts/build_api_docs.py --check
"$PYTHON" scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
"$PYTHON" scripts/render_manuscript.py --root . --check
"$PYTHON" -B -m unittest tests/test_repository_standard.py tests/test_verify_tracks.py tests/test_scoped_review.py
