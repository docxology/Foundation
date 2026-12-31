"""The hash-pinned Foundation tooling runtime for Linux x86-64 and macOS arm64."""

from __future__ import annotations

import hashlib
import importlib
import os
import platform
from pathlib import Path
import stat
import subprocess
import sys


VERSION = (3, 15, 3)
NUMPY_VERSION = "2.6.0"
HOST = (sys.platform, platform.machine())
LINUX = ("linux", "x86_64")
MACOS = ("darwin", "arm64")
EXECUTABLES = {
    LINUX: "a4d8b40f1a567a1d9de2b0b033392e558633d2fc30b0698266ce996e475b741f",
    MACOS: "c5a3f92722dc7437ea3feeac96be4effe32f18e5d265ce884481f3472e281520",
}
NUMERIC_ENVIRONMENT = {
    "OPENBLAS_CORETYPE": "Prescott",
    "OPENBLAS_NUM_THREADS": "1",
    "NPY_DISABLE_CPU_FEATURES": "X86_V3,X86_V4,AVX512_ICL,AVX512_SPR",
} if HOST == LINUX else {"VECLIB_MAXIMUM_THREADS": "1"}
TOOLCHAIN = Path(
    "foundation-coordination-v1/research-runtime-v1/toolchains/"
    f"cpython-3.15.3-{HOST[0]}-{HOST[1]}"
)
PYTHON = Path("bin/python3.15")
STDLIB = Path("lib/python3.15")
PYTHON_ZIP = Path("lib/python315.zip")
SITE_PACKAGES = STDLIB / "site-packages"
WRAPPER = "experiments/lm_core/run_exact_tooling.sh"
REPO_ROOT = Path(__file__).resolve().parents[2]


class RuntimeIdentityError(RuntimeError):
    """The pinned tooling runtime could not be authenticated."""


def sha256_file(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def toolchain_root(repo: Path) -> Path:
    try:
        common = subprocess.check_output(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            cwd=repo,
            encoding="utf-8",
        ).strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeIdentityError("cannot locate Foundation's Git common directory") from exc
    if not common:
        raise RuntimeIdentityError("cannot locate Foundation's Git common directory")
    return Path(common).resolve(strict=True) / TOOLCHAIN


def verify_executable(root: Path) -> Path:
    if HOST not in EXECUTABLES:
        raise RuntimeIdentityError("unsupported tooling platform")
    executable = root / PYTHON
    try:
        info = executable.stat(follow_symlinks=False)
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_nlink != 1
            or not info.st_mode & 0o111
            or executable.resolve(strict=True) != executable
            or sha256_file(executable) != EXECUTABLES[HOST]
        ):
            raise RuntimeIdentityError("tooling Python executable identity differs")
    except OSError as exc:
        raise RuntimeIdentityError("tooling Python unavailable; run ci/install_exact_tooling.py") from exc
    return executable


def authenticate_process(root: Path) -> None:
    try:
        if (
            sys.implementation.name != "cpython"
            or sys.version_info[:3] != VERSION
            or sys.flags.isolated != 1
            or sys.flags.no_user_site != 1
            or sys.flags.dont_write_bytecode != 1
            or not sys.dont_write_bytecode
            or Path(sys.executable).resolve(strict=True) != verify_executable(root)
        ):
            raise RuntimeIdentityError("tooling Python process identity differs")
    except OSError as exc:
        raise RuntimeIdentityError("tooling Python process identity is unavailable") from exc
    if any(os.environ.get(name) != value for name, value in NUMERIC_ENVIRONMENT.items()):
        raise RuntimeIdentityError("tooling NumPy execution profile differs")


def runtime_import_path(root: Path) -> list[str]:
    return [
        str(root / path)
        for path in (PYTHON_ZIP, STDLIB, STDLIB / "lib-dynload", SITE_PACKAGES)
    ]


def verify_installed_numpy(root: Path) -> None:
    expected = root / SITE_PACKAGES / "numpy/__init__.py"
    old_path = sys.path[:]
    try:
        if expected.resolve(strict=True) != expected:
            raise RuntimeIdentityError("tooling NumPy path differs")
        sys.path[:] = runtime_import_path(root)
        numpy = importlib.import_module("numpy")
        origin = getattr(numpy, "__file__", None)
        if (
            getattr(numpy, "__version__", None) != NUMPY_VERSION
            or not isinstance(origin, str)
            or Path(origin).resolve(strict=True) != expected
        ):
            raise RuntimeIdentityError("tooling NumPy identity differs")
    except (ImportError, OSError) as exc:
        raise RuntimeIdentityError("tooling NumPy identity is unavailable") from exc
    finally:
        sys.path[:] = old_path


def probe_installed(root: Path) -> Path:
    executable = verify_executable(root)
    probe = (
        "import pathlib,runpy,sys;"
        "root=pathlib.Path(sys.argv[2]);"
        "runtime=runpy.run_path(sys.argv[1]);"
        "runtime['authenticate_process'](root);"
        "runtime['verify_installed_numpy'](root)"
    )
    try:
        subprocess.run(
            [str(executable), "-I", "-B", "-c", probe, __file__, str(root)],
            check=True,
            env=os.environ | NUMERIC_ENVIRONMENT,
        )
    except subprocess.CalledProcessError as exc:
        raise RuntimeIdentityError("tooling Python or NumPy failed authentication") from exc
    return executable


def main(argv: list[str]) -> None:
    try:
        executable = probe_installed(toolchain_root(REPO_ROOT))
        os.chdir(REPO_ROOT)
        os.environ.update(NUMERIC_ENVIRONMENT)
        os.execv(executable, [str(executable), "-I", "-B", *argv])
    except (OSError, RuntimeIdentityError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(42) from exc


if __name__ == "__main__":
    main(sys.argv[1:])
