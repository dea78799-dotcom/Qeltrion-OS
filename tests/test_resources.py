import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qeltrion-resources"


class QeltrionResourcesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name) / "root"
        self.proc = self.root / "proc"
        self.proc.mkdir(parents=True)
        (self.proc / "stat").write_text(
            "cpu 100 0 50 800 10 0 0 0 0 0\n"
            "cpu0 30 0 15 200 2 0 0 0 0 0\n",
            encoding="utf-8",
        )
        (self.proc / "cpuinfo").write_text(
            "processor : 0\nmodel name : Test CPU\n"
            "processor : 1\nprocessor : 2\nprocessor : 3\n",
            encoding="utf-8",
        )
        (self.proc / "loadavg").write_text("0.25 0.50 0.75 1/100 1234\n", encoding="utf-8")
        (self.proc / "meminfo").write_text(
            "MemTotal:       8192000 kB\n"
            "MemAvailable:   4096000 kB\n"
            "SwapTotal:      1024 kB\n"
            "SwapFree:        512 kB\n",
            encoding="utf-8",
        )
        (self.proc / "uptime").write_text("90061.50 1000.00\n", encoding="utf-8")
        self.bin = pathlib.Path(self.temp.name) / "bin"
        self.bin.mkdir()
        df = self.bin / "df"
        df.write_text(
            '#!/bin/sh\nprintf "Filesystem Size Used Avail Use%% Mounted on\\n/dev/test 20G 5G 15G 25%% /\\n"\n',
            encoding="utf-8",
        )
        df.chmod(0o755)
        sleep = self.bin / "sleep"
        sleep.write_text(
            '#!/bin/sh\ncat > "$RESOURCE_PROC/stat" <<\'EOF\'\n'
            "cpu 140 0 60 820 20 0 0 0 0 0\n"
            "cpu0 40 0 20 205 3 0 0 0 0 0\n"
            "EOF\n",
            encoding="utf-8",
        )
        sleep.chmod(0o755)

    def _run(self, *args):
        env = os.environ.copy()
        env["QELTRION_ROOT"] = str(self.root)
        env["RESOURCE_PROC"] = str(self.proc)
        env["QELTRION_PROC_ROOT"] = str(self.proc)
        env["PATH"] = str(self.bin) + os.pathsep + env.get("PATH", "")
        return subprocess.run(
            ["/bin/sh", str(SCRIPT), *args],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

    def test_status_reports_cpu_usage_and_logical_core_count(self):
        result = self._run("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CPU logical cores: 4", result.stdout)
        self.assertIn("CPU usage: 62.5%", result.stdout)
        self.assertIn("CPU load average (1m/5m/15m): 0.25 0.50 0.75", result.stdout)

    def test_status_reports_memory_and_swap_usage(self):
        result = self._run("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Memory total: 7.81 GiB", result.stdout)
        self.assertIn("Memory available: 3.91 GiB", result.stdout)
        self.assertIn("Memory used: 3.91 GiB", result.stdout)
        self.assertIn("Swap total: 1.00 MiB", result.stdout)
        self.assertIn("Swap used: 0.50 MiB", result.stdout)

    def test_status_reports_root_disk_and_multi_day_uptime(self):
        result = self._run("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Root filesystem: /dev/test 20G 5G 15G 25%", result.stdout)
        self.assertIn("Uptime: 1d 01:01:01", result.stdout)

    def test_missing_cpu_counters_are_reported_as_unavailable(self):
        (self.proc / "stat").unlink()
        result = self._run("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CPU usage: unavailable", result.stdout)

    def test_invalid_watch_interval_is_rejected(self):
        result = self._run("watch", "0")
        self.assertEqual(result.returncode, 2)
        self.assertIn("interval", result.stderr.lower())

    def test_unknown_command_is_rejected(self):
        result = self._run("kill")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown command", result.stderr)


if __name__ == "__main__":
    unittest.main()
