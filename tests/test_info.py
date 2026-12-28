import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qeltrion-info"


class QeltrionInfoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name) / "root"
        (self.root / "etc").mkdir(parents=True)
        (self.root / "proc").mkdir()
        (self.root / "etc/os-release").write_text(
            'NAME="Qeltrion OS"\nVERSION_ID="0.1"\nID=qeltrion\n',
            encoding="utf-8",
        )
        (self.root / "proc/meminfo").write_text(
            "MemTotal:       8192000 kB\nMemAvailable:   4096000 kB\n",
            encoding="utf-8",
        )
        (self.root / "proc/uptime").write_text("3661.50 100.00\n", encoding="utf-8")
        self.bin = pathlib.Path(self.temp.name) / "bin"
        self.bin.mkdir()
        uname = self.bin / "uname"
        uname.write_text(
            '#!/bin/sh\ncase "$1" in -s) echo Linux;; -r) echo 6.12.0-test;; -m) echo x86_64;; esac\n',
            encoding="utf-8",
        )
        uname.chmod(0o755)
        df = self.bin / "df"
        df.write_text(
            '#!/bin/sh\nprintf "Filesystem Size Used Avail Use%% Mounted on\\n/dev/test 20G 5G 15G 25%% /\\n"\n',
            encoding="utf-8",
        )
        df.chmod(0o755)

    def _run(self):
        env = os.environ.copy()
        env["QELTRION_ROOT"] = str(self.root)
        env["PATH"] = str(self.bin) + os.pathsep + env.get("PATH", "")
        return subprocess.run(
            ["/bin/sh", str(SCRIPT), "status"],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

    def test_reports_os_kernel_architecture_and_uptime(self):
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stderr)
        for expected in ("Qeltrion OS", "0.1", "Linux", "6.12.0-test", "x86_64", "01:01:01"):
            self.assertIn(expected, result.stdout)

    def test_reports_memory_in_gib(self):
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Memory total: 7.81 GiB", result.stdout)
        self.assertIn("Memory available: 3.91 GiB", result.stdout)

    def test_reports_root_filesystem_capacity(self):
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("/dev/test 20G 5G 15G 25%", result.stdout)

    def test_missing_os_release_uses_safe_fallback(self):
        (self.root / "etc/os-release").unlink()
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Distribution: unknown", result.stdout)

    def test_invalid_command_is_rejected(self):
        env = os.environ.copy()
        result = subprocess.run(
            ["/bin/sh", str(SCRIPT), "mutate"],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown command", result.stderr)


if __name__ == "__main__":
    unittest.main()
