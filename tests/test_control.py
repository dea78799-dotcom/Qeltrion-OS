import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qeltrion-control"


class QeltrionControlTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.bin = pathlib.Path(self.temp.name) / "bin"
        self.bin.mkdir()
        for name in ("qeltrion-battery", "qeltrion-apps", "qeltrion-time", "qeltrion-audit", "qeltrion-info", "qeltrion-processes", "qeltrion-resources", "qeltrion-services"):
            command = self.bin / name
            command.write_text(
                "#!/bin/sh\nprintf '%s called: %s\\n' '" + name + "' \"$*\"\n",
                encoding="utf-8",
            )
            command.chmod(0o755)

    def _run(self, choices):
        env = os.environ.copy()
        env["PATH"] = str(self.bin) + os.pathsep + env.get("PATH", "")
        return subprocess.run(
            ["/bin/sh", str(SCRIPT)],
            input=choices,
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

    def test_menu_dispatches_battery_command(self):
        result = self._run("1\n0\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("qeltrion-battery called: status", result.stdout)

    def test_menu_dispatches_apps_and_time_commands(self):
        result = self._run("2\n3\n0\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("qeltrion-apps called: list", result.stdout)
        self.assertIn("qeltrion-time called: status", result.stdout)

    def test_menu_dispatches_read_only_audit(self):
        result = self._run("4\n0\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("qeltrion-audit called:", result.stdout)

    def test_menu_dispatches_system_information(self):
        result = self._run("5\n0\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("qeltrion-info called: status", result.stdout)

    def test_menu_dispatches_read_only_process_inventory(self):
        result = self._run("6\n0\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("qeltrion-processes called: list", result.stdout)

    def test_menu_dispatches_resource_monitor_status(self):
        result = self._run("7\n0\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("qeltrion-resources called: status", result.stdout)

    def test_menu_dispatches_read_only_service_status(self):
        result = self._run("8\\n0\\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("qeltrion-services called: status", result.stdout)

    def test_invalid_choice_is_rejected_and_menu_continues(self):
        result = self._run("9\n0\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Invalid selection", result.stdout)
        self.assertNotIn("called:", result.stdout)


if __name__ == "__main__":
    unittest.main()
