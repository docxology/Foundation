#!/usr/bin/env python3
"""Provision the locked Foundation tooling runtime."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.request import urlopen


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from experiments.lm_core import exact_tooling


# Astral python-build-standalone install_only archives and matching PyPI wheels.
ARCHIVES = {
    exact_tooling.LINUX: (
        "x86_64-unknown-linux-gnu",
        "77d546b24ce1aa47a12680ce41ed6daab65f55777fe56de6592a1bab71dbe49f",
        "81/dd/fba2ed4157ceb7698c2f52fb5449a016cb6d67c94d164731e7e8a47384b1",
        "numpy-2.6.0-cp315-cp315-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl",
        "a4dee695afd03c6d593db7aed91dfbfae00b7eb3d4381cf3ce3e751291f08213",
    ),
    exact_tooling.MACOS: (
        "aarch64-apple-darwin",
        "9c1903c3ab5bfc0af38a946b434b03e85c5a531f4ca1d13271f599e606a52536",
        "14/4b/789560cc452bf6d3c67d3de1ed0e8d91a9dc79654b83bb55cd497da04d11",
        "numpy-2.6.0-cp315-cp315-macosx_14_0_arm64.whl",
        "8d668b48a8562c54233a5d0a911e3e0da3a687cefbb00a754baed77777dd1f74",
    ),
}


def acquire(source: Path | None, url: str, destination: Path, digest: str) -> None:
    if source is None:
        with urlopen(url, timeout=60) as response, destination.open("xb") as output:
            shutil.copyfileobj(response, output)
    else:
        shutil.copyfile(source, destination)
    if exact_tooling.sha256_file(destination) != digest:
        raise exact_tooling.RuntimeIdentityError(f"artifact SHA-256 differs: {destination.name}")


def install(root: Path, python_archive: Path | None, numpy_wheel: Path | None) -> None:
    if root.exists() or root.is_symlink():
        exact_tooling.probe_installed(root)
        return
    root.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".install-tooling-", dir=root.parent) as directory:
        stage = Path(directory)
        archive = stage / "python.tar.gz"
        target, python_hash, path, filename, wheel_hash = ARCHIVES[exact_tooling.HOST]
        url = (
            "https://github.com/astral-sh/python-build-standalone/releases/download/20261215/"
            f"cpython-3.15.3%2B20261215-{target}-install_only.tar.gz"
        )
        wheel = stage / filename
        acquire(python_archive, url, archive, python_hash)
        acquire(numpy_wheel, f"https://files.pythonhosted.org/packages/{path}/{filename}",
                wheel, wheel_hash)
        with tarfile.open(archive, mode="r:gz") as package:
            package.extractall(stage, filter="data")
        toolchain = stage / "python"
        executable = exact_tooling.verify_executable(toolchain)
        subprocess.run(
            [
                str(executable), "-I", "-B", "-m", "pip", "--isolated", "install",
                "--no-index", "--no-deps", "--no-compile", "--disable-pip-version-check",
                str(wheel),
            ],
            check=True,
            # pip's isolation flag still permits global and site config files.
            env=os.environ | {"PIP_CONFIG_FILE": os.devnull},
        )
        exact_tooling.probe_installed(toolchain)
        toolchain.rename(root)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python-archive", type=Path)
    parser.add_argument("--numpy-wheel", type=Path)
    args = parser.parse_args(argv)
    if exact_tooling.HOST not in ARCHIVES:
        parser.error("the exact tooling distribution requires Linux x86-64 or macOS 14+ arm64")
    try:
        root = exact_tooling.toolchain_root(REPO_ROOT)
        install(root, args.python_archive, args.numpy_wheel)
        print(root / exact_tooling.PYTHON)
    except (OSError, tarfile.TarError, subprocess.CalledProcessError, exact_tooling.RuntimeIdentityError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 42
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
