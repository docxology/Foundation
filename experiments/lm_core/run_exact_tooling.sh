#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
exec -- "${FOUNDATION_TOOLING_BOOTSTRAP_PYTHON:-python3.15}" -I -B -S "${script_dir}/exact_tooling.py" "$@"
