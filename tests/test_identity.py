import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qeltrion-identity"


class QeltrionIdentityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name) / "root"
        (self.root / "etc").mkdir(parents=True)
        (self.root / "usr/lib").mkdir(parents=True)
        (self.root / "usr/lib/os-release").write_text(
            'NAME="Debian GNU/Linux"\nID=debian\nVERSION_ID="13"\n',
            encoding="utf-8",
        )
        (self.root / "etc/os-release").symlink_to("../usr/lib/os-release")

    def test_applies_qeltrion_identity_without_overwriting_upstream_os_release(self):
        env = os.environ.copy()
        env["QELTRION_TARGET_ROOT"] = str(self.root)
        result = subprocess.run(
            ["/bin/sh", str(SCRIPT)],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        release = (self.root / "etc/os-release").read_text(encoding="utf-8")
        self.assertIn('NAME="Qeltrion OS"', release)
        self.assertIn('ID=qeltrion', release)
        self.assertIn('ID_LIKE=debian', release)
        self.assertIn('VERSION_ID="0.1"', release)
        self.assertIn('VERSION_CODENAME=prototype', release)
        self.assertIn('DEBIAN_CODENAME=trixie', release)
        self.assertFalse((self.root / "etc/os-release").is_symlink())
        self.assertIn(
            'NAME="Debian GNU/Linux"',
            (self.root / "usr/lib/os-release").read_text(encoding="utf-8"),
        )

    def test_sets_live_hostname_and_console_banners(self):
        env = os.environ.copy()
        env["QELTRION_TARGET_ROOT"] = str(self.root)
        result = subprocess.run(
            ["/bin/sh", str(SCRIPT)],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            (self.root / "etc/hostname").read_text(encoding="utf-8"),
            "qeltrion\n",
        )
        self.assertIn(
            "Qeltrion OS 0.1 Prototype",
            (self.root / "etc/issue").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "Qeltrion OS 0.1 Prototype",
            (self.root / "etc/issue.net").read_text(encoding="utf-8"),
        )

    def test_rejects_non_directory_target_root(self):
        env = os.environ.copy()
        env["QELTRION_TARGET_ROOT"] = str(self.root / "missing")
        result = subprocess.run(
            ["/bin/sh", str(SCRIPT)],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("target root", result.stderr.lower())


if __name__ == "__main__":
    unittest.main()
