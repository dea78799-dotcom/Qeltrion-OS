import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qeltrion-processes"


class QeltrionProcessesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.proc = pathlib.Path(self.temp.name) / "proc"
        self._process(42, "worker process", "S (sleeping)", "1536 kB")
        self._process(7, "init", "R (running)", "2048 kB")
        self.bin = pathlib.Path(self.temp.name) / "bin"
        self.bin.mkdir()

    def _process(self, pid, name, state, rss=None):
        directory = self.proc / str(pid)
        directory.mkdir(parents=True, exist_ok=True)
        lines = [f"Name:\t{name}", f"State:\t{state}"]
        if rss is not None:
            lines.append(f"VmRSS:\t{rss}")
        (directory / "status").write_text("\n".join(lines) + "\n", encoding="utf-8")
        (directory / "cmdline").write_text("private-command-argument\0secret\0", encoding="utf-8")
        (directory / "environ").write_text("PRIVATE_TOKEN=do-not-read\0", encoding="utf-8")

    def _run(self, *args, proc_root=None):
        env = os.environ.copy()
        env["QELTRION_PROC_ROOT"] = str(proc_root if proc_root is not None else self.proc)
        return subprocess.run(
            ["/bin/sh", str(SCRIPT), *args],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

    def test_lists_pid_name_state_and_resident_memory_sorted_by_pid(self):
        result = self._run("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertLess(lines.index(next(line for line in lines if line.startswith("7 "))),
                        lines.index(next(line for line in lines if line.startswith("42 "))))
        self.assertIn("worker process", result.stdout)
        self.assertIn("S (sleeping)", result.stdout)
        self.assertIn("1536 kB", result.stdout)

    def test_missing_rss_is_reported_as_unavailable(self):
        self._process(99, "no-rss", "S (sleeping)")
        result = self._run("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertRegex(result.stdout, r"99\s+no-rss\s+S \(sleeping\)\s+unknown")

    def test_does_not_expose_command_lines_or_environment(self):
        result = self._run("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("private-command-argument", result.stdout)
        self.assertNotIn("PRIVATE_TOKEN", result.stdout)
        self.assertNotIn("secret", result.stdout)

    def test_empty_proc_root_reports_no_processes(self):
        empty = pathlib.Path(self.temp.name) / "empty-proc"
        empty.mkdir()
        result = self._run("list", proc_root=empty)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No processes found", result.stdout)

    def test_missing_proc_root_fails_clearly(self):
        missing = pathlib.Path(self.temp.name) / "missing"
        result = self._run("list", proc_root=missing)
        self.assertEqual(result.returncode, 1)
        self.assertIn("not available", result.stderr.lower())

    def test_invalid_command_is_rejected(self):
        result = self._run("kill", "42")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown command", result.stderr)


if __name__ == "__main__":
    unittest.main()
