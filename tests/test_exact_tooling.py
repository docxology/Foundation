"""Offline checks for the authenticated Foundation tooling runtime."""

from contextlib import redirect_stderr
import hashlib
import io
import os
from pathlib import Path
import tarfile
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from ci import install_exact_tooling as installer
from experiments.lm_core import exact_tooling as tooling


class ExactToolingTests(unittest.TestCase):
    def setUp(self):
        self.scratch = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = self.scratch / "toolchain"
        self.executable = self.root / tooling.PYTHON
        self.python_bytes = b"synthetic interpreter fixture\n"
        self.python_digest = hashlib.sha256(self.python_bytes).hexdigest()
        self.environment = self.enterContext(mock.patch.object(installer, "urlopen"))
        self.addCleanup(self.environment.assert_not_called)

    def make_executable(self):
        self.executable.parent.mkdir(parents=True)
        self.executable.write_bytes(self.python_bytes)
        self.executable.chmod(0o700)

    def test_executable_digest_is_selected_by_platform(self):
        self.make_executable()
        for platform in (tooling.LINUX, tooling.MACOS):
            with (
                self.subTest(platform=platform),
                mock.patch.object(tooling, "HOST", platform),
                mock.patch.dict(tooling.EXECUTABLES, {platform: self.python_digest}),
            ):
                self.assertEqual(tooling.verify_executable(self.root), self.executable)

    def test_executable_refuses_links_and_wrong_bytes(self):
        self.make_executable()
        alternate = self.scratch / "alternate-python"
        alias = self.scratch / "alias"
        with (
            mock.patch.object(tooling, "HOST", tooling.LINUX),
            mock.patch.dict(tooling.EXECUTABLES, {tooling.LINUX: self.python_digest}),
        ):
            with self.subTest(case="hard link"):
                alternate.hardlink_to(self.executable)
                with self.assertRaises(tooling.RuntimeIdentityError):
                    tooling.verify_executable(self.root)
                alternate.unlink()
            with self.subTest(case="symlinked parent"):
                alias.symlink_to(self.root, target_is_directory=True)
                with self.assertRaises(tooling.RuntimeIdentityError):
                    tooling.verify_executable(alias)
            with self.subTest(case="symlinked executable"):
                self.executable.rename(alternate)
                self.executable.symlink_to(alternate)
                with self.assertRaises(tooling.RuntimeIdentityError):
                    tooling.verify_executable(self.root)
                self.executable.unlink()
                alternate.rename(self.executable)
            with self.subTest(case="nonexecutable mode"):
                self.executable.chmod(0o600)
                with self.assertRaises(tooling.RuntimeIdentityError):
                    tooling.verify_executable(self.root)
                self.executable.chmod(0o700)
            with self.subTest(case="digest mismatch"):
                self.executable.write_bytes(b"changed")
                with self.assertRaises(tooling.RuntimeIdentityError):
                    tooling.verify_executable(self.root)

    def test_unsupported_platform_refuses_before_resolving_install_path(self):
        with (
            mock.patch.object(tooling, "HOST", ("win32", "amd64")),
            mock.patch.object(tooling, "toolchain_root") as resolve_root,
            redirect_stderr(io.StringIO()),
        ):
            with self.assertRaisesRegex(tooling.RuntimeIdentityError, "unsupported"):
                tooling.verify_executable(self.root)
            with self.assertRaises(SystemExit) as error:
                installer.main([])
        self.assertEqual(error.exception.code, 2)
        resolve_root.assert_not_called()

    def test_install_refuses_corrupt_archive_and_wheel_before_extraction(self):
        archive = self.scratch / "download.tar.gz"
        wheel = self.scratch / "download.whl"
        archive_bytes = b"archive fixture"
        wheel_bytes = b"wheel fixture"
        archive_hash = hashlib.sha256(archive_bytes).hexdigest()
        wheel_hash = hashlib.sha256(wheel_bytes).hexdigest()
        for platform in (tooling.LINUX, tooling.MACOS):
            target, _, url_path, filename, _ = installer.ARCHIVES[platform]
            entry = (target, archive_hash, url_path, filename, wheel_hash)
            for invalid in (archive, wheel):
                with (
                    self.subTest(platform=platform, invalid=invalid.suffix),
                    mock.patch.object(tooling, "HOST", platform),
                    mock.patch.dict(installer.ARCHIVES, {platform: entry}),
                    mock.patch.object(installer.tarfile, "open") as extract,
                ):
                    archive.write_bytes(archive_bytes)
                    wheel.write_bytes(wheel_bytes)
                    invalid.write_bytes(b"corrupt")
                    expected_name = "python.tar.gz" if invalid == archive else filename
                    with self.assertRaisesRegex(tooling.RuntimeIdentityError, expected_name):
                        installer.install(self.root, archive, wheel)
                    extract.assert_not_called()
                    self.assertFalse(self.root.exists())
                    self.assertEqual(sorted(self.scratch.iterdir()), sorted((archive, wheel)))

    def test_install_refuses_archive_entries_outside_staging(self):
        archive = self.scratch / "download.tar.gz"
        wheel = self.scratch / "download.whl"
        member = tarfile.TarInfo("../unexpected")
        member.size = 5
        with tarfile.open(archive, "w:gz") as package:
            package.addfile(member, io.BytesIO(b"extra"))
        wheel.write_bytes(b"wheel fixture")
        platform = tooling.LINUX
        target, _, url_path, filename, _ = installer.ARCHIVES[platform]
        entry = (target, tooling.sha256_file(archive), url_path, filename, tooling.sha256_file(wheel))
        with (
            mock.patch.object(tooling, "HOST", platform),
            mock.patch.dict(installer.ARCHIVES, {platform: entry}),
            self.assertRaises(tarfile.FilterError),
        ):
            installer.install(self.root, archive, wheel)
        self.assertFalse(self.root.exists())
        self.assertFalse((self.scratch / "unexpected").exists())

    def test_install_disables_pip_configuration(self):
        archive = self.scratch / "download.tar.gz"
        wheel = self.scratch / "download.whl"
        member = tarfile.TarInfo((Path("python") / tooling.PYTHON).as_posix())
        member.mode = 0o700
        member.size = len(self.python_bytes)
        with tarfile.open(archive, "w:gz") as package:
            package.addfile(member, io.BytesIO(self.python_bytes))
        wheel.write_bytes(b"wheel fixture")
        platform = tooling.LINUX
        target, _, url_path, filename, _ = installer.ARCHIVES[platform]
        entry = (target, tooling.sha256_file(archive), url_path, filename, tooling.sha256_file(wheel))
        config = str(self.scratch / "pip.conf")
        with (
            mock.patch.object(tooling, "HOST", platform),
            mock.patch.dict(tooling.EXECUTABLES, {platform: self.python_digest}),
            mock.patch.dict(installer.ARCHIVES, {platform: entry}),
            mock.patch.dict(os.environ, {"PIP_CONFIG_FILE": config}),
            mock.patch.object(installer.subprocess, "run") as run,
            mock.patch.object(tooling, "probe_installed") as probe,
        ):
            installer.install(self.root, archive, wheel)
            self.assertEqual(os.environ["PIP_CONFIG_FILE"], config)
        run.assert_called_once()
        probe.assert_called_once()
        stage_toolchain = probe.call_args.args[0]
        self.assertEqual(
            run.call_args.args[0],
            [
                str(stage_toolchain / tooling.PYTHON), "-I", "-B", "-m", "pip",
                "--isolated", "install", "--no-index", "--no-deps", "--no-compile",
                "--disable-pip-version-check", str(stage_toolchain.parent / filename),
            ],
        )
        self.assertTrue(run.call_args.kwargs["check"])
        child_environment = run.call_args.kwargs.get("env", {})
        self.assertEqual(child_environment.get("PIP_CONFIG_FILE"), os.devnull)
        self.assertEqual(self.executable.read_bytes(), self.python_bytes)

    def test_install_refuses_to_replace_existing_wrong_executable(self):
        self.make_executable()
        with (
            mock.patch.object(tooling, "HOST", tooling.LINUX),
            mock.patch.object(installer, "acquire") as acquire,
            self.assertRaises(tooling.RuntimeIdentityError),
        ):
            installer.install(self.root, None, None)
        acquire.assert_not_called()
        self.assertEqual(self.executable.read_bytes(), self.python_bytes)

    def test_numpy_origin_must_match_installation(self):
        numpy_init = self.root / tooling.SITE_PACKAGES / "numpy/__init__.py"
        numpy_init.parent.mkdir(parents=True)
        numpy_init.touch()
        alternate = self.scratch / "elsewhere.py"
        alternate.touch()
        numpy = SimpleNamespace(__file__=str(alternate), __version__=tooling.NUMPY_VERSION)
        with mock.patch.object(tooling.importlib, "import_module", return_value=numpy) as load:
            with self.assertRaisesRegex(tooling.RuntimeIdentityError, "NumPy identity differs"):
                tooling.verify_installed_numpy(self.root)
            load.assert_called_once_with("numpy")
            load.reset_mock()
            numpy_init.unlink()
            numpy_init.symlink_to(alternate)
            with self.assertRaisesRegex(tooling.RuntimeIdentityError, "NumPy path differs"):
                tooling.verify_installed_numpy(self.root)
            load.assert_not_called()


if __name__ == "__main__":
    unittest.main()
