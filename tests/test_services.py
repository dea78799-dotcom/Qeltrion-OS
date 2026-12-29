import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qeltrion-services"


class QeltrionServicesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.bin = pathlib.Path(self.temp.name) / "bin"
        self.bin.mkdir()
        self.log = pathlib.Path(self.temp.name) / "systemctl.log"
        self.systemctl = self.bin / "systemctl"
        self.systemctl.write_text(
            "#!/bin/sh\n"
            "printf '%s\\n' \"$*\" >> \"$QELTRION_SYSTEMCTL_LOG\"\n"
            "case \"$1\" in\n"
            "  is-system-running)\n"
            "    state=${QELTRION_TEST_SYSTEM_STATE:-running}\n"
            "    printf '%s\\n' \"$state\"\n"
            "    [ \"$state\" != degraded ] || exit 1\n"
            "    ;;\n"
            "  list-units)\n"
            "    printf '%s\\n' 'UNIT LOAD ACTIVE SUB DESCRIPTION' 'ssh.service loaded active running OpenSSH server'\n"
            "    ;;\n"
            "  --failed)\n"
            "    printf '%s\\n' 'failed.service loaded failed failed Example failed service'\n"
            "    ;;\n"
            "  *) exit 99 ;;\n"
            "esac\n",
            encoding="utf-8",
        )
        self.systemctl.chmod(0o755)

    def _run(self, *args, state=None, systemctl=None):
        env = os.environ.copy()
        env["QELTRION_SYSTEMCTL"] = str(systemctl or self.systemctl)
        env["QELTRION_SYSTEMCTL_LOG"] = str(self.log)
        if state is not None:
            env["QELTRION_TEST_SYSTEM_STATE"] = state
        else:
            env.pop("QELTRION_TEST_SYSTEM_STATE", None)
        return subprocess.run(
            ["/bin/sh", str(SCRIPT), *args],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

    def test_status_reports_running_systemd_state(self):
        result = self._run("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("System state: running", result.stdout)
        self.assertEqual(self.log.read_text(encoding="utf-8").strip(), "is-system-running")

    def test_degraded_state_is_reported_without_being_hidden_as_command_failure(self):
        result = self._run("status", state="degraded")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("System state: degraded", result.stdout)
        self.assertIn("Warning:", result.stdout)

    def test_list_reports_all_service_units_without_paging(self):
        result = self._run("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ssh.service", result.stdout)
        self.assertEqual(
            self.log.read_text(encoding="utf-8").strip(),
            "list-units --type=service --all --no-pager --plain",
        )

    def test_failed_reports_failed_service_units(self):
        result = self._run("failed")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("failed.service", result.stdout)
        self.assertEqual(
            self.log.read_text(encoding="utf-8").strip(),
            "--failed --type=service --no-legend --no-pager",
        )

    def test_unrecognized_system_state_is_reported_as_unavailable(self):
        result = self._run("status", state="unexpected-state")
        self.assertEqual(result.returncode, 1)
        self.assertIn("unrecognized", result.stderr.lower())

    def test_missing_systemctl_is_reported_clearly(self):
        missing = pathlib.Path(self.temp.name) / "missing-systemctl"
        result = self._run("status", systemctl=missing)
        self.assertEqual(result.returncode, 1)
        self.assertIn("not available", result.stderr.lower())

    def test_service_manager_errors_are_not_reported_as_healthy(self):
        broken = pathlib.Path(self.temp.name) / "broken-systemctl"
        broken.write_text(
            "#!/bin/sh\nprintf 'system bus unavailable\\n' >&2\nexit 5\n",
            encoding="utf-8",
        )
        broken.chmod(0o755)
        result = self._run("status", systemctl=broken)
        self.assertEqual(result.returncode, 1)
        self.assertIn("unavailable", result.stderr.lower())

    def test_mutating_service_commands_are_not_supported(self):
        for action in ("start", "stop", "restart", "enable", "disable"):
            with self.subTest(action=action):
                result = self._run(action, "ssh.service")
                self.assertEqual(result.returncode, 2)
                self.assertIn("Unknown command", result.stderr)
        self.assertFalse(self.log.exists())

    def test_unknown_command_is_rejected(self):
        result = self._run("kill")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown command", result.stderr)

    def test_extra_arguments_are_rejected(self):
        result = self._run("status", "ssh.service")
        self.assertEqual(result.returncode, 2)
        self.assertIn("does not accept", result.stderr)


if __name__ == "__main__":
    unittest.main()
