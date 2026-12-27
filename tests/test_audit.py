import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qeltrion-audit"


class AuditScriptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.tmp = pathlib.Path(self.temp.name)
        self.fixture = self.tmp / "root"
        (self.fixture / "etc/apt/sources.list.d").mkdir(parents=True)
        (self.fixture / "etc/os-release").write_text(
            'PRETTY_NAME="Debian GNU/Linux 13 (trixie)"\nVERSION_ID="13"\n',
            encoding="utf-8",
        )
        (self.fixture / "etc/passwd").write_text(
            "root:$6$DO_NOT_LEAK:0:0:root:/root:/bin/bash\n"
            "liveuser:x:1000:1000:Live User:/home/liveuser:/bin/sh\n",
            encoding="utf-8",
        )
        (self.fixture / "etc/group").write_text(
            "sudo:x:27:liveuser\nusers:x:100:liveuser\n", encoding="utf-8"
        )
        (self.fixture / "etc/apt/sources.list").write_text(
            "# disabled\n"
            "deb https://alice:secret@example.invalid/debian trixie main\n",
            encoding="utf-8",
        )
        (self.fixture / "etc/apt/sources.list.d/extra.sources").write_text(
            "Types: deb\nURIs: https://token:abc@example.invalid/security\n"
            "Suites: trixie-security\nComponents: main\n"
            "Signed-By: /etc/apt/keyrings/debian.asc\n",
            encoding="utf-8",
        )
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.log = self.tmp / "commands.log"
        for name in ("awk", "sed"):
            (self.bin / name).symlink_to(pathlib.Path("/usr/bin") / name)
        self._stub("date", 'printf "2026-12-28T00:00:00Z\\n"')
        self._stub("uname", 'printf "Linux test 6.12.0 x86_64 GNU/Linux\\n"')
        self._stub("id", 'printf "0\\n"')
        self._stub("findmnt", 'printf "/ overlay overlay rw,relatime\\n"')
        self._stub("dpkg-query", 'printf "base-files\\t13\\n"')
        self._stub("systemctl", 'printf "ssh.service disabled\\n"')
        self._stub("ss", 'printf "LISTEN 0 128 127.0.0.1:22 0.0.0.0:*\\n"')
        self._stub("nft", 'printf "table inet filter { }\\n"')
        self._stub("iptables", 'printf "%s\\n" "-P INPUT ACCEPT"')
        self._stub("ufw", 'printf "Status: inactive\\n"')
        for name in ("apt", "apt-get", "dpkg"):
            self._stub(name, 'printf "unexpected mutating command\\n" >&2; exit 99')

    def _stub(self, name, body):
        path = self.bin / name
        path.write_text(
            "#!/bin/sh\n"
            f"printf '%s %s\\n' '{name}' \"$*\" >> \"$AUDIT_TEST_LOG\"\n"
            f"{body}\n",
            encoding="utf-8",
        )
        path.chmod(0o755)

    def _run(self, extra_path=None, args=()):
        env = os.environ.copy()
        env["QELTRION_AUDIT_ROOT"] = str(self.fixture)
        env["AUDIT_TEST_LOG"] = str(self.log)
        env["PATH"] = str(extra_path or self.bin)
        return subprocess.run(
            ["/bin/sh", str(SCRIPT), *args],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

    def test_reports_inventory_without_exposing_password_hashes_or_uri_credentials(self):
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Debian GNU/Linux 13 (trixie)", result.stdout)
        self.assertIn("base-files", result.stdout)
        self.assertIn("liveuser", result.stdout)
        self.assertIn("sudo", result.stdout)
        self.assertIn("trixie-security", result.stdout)
        self.assertIn("[REDACTED]@example.invalid", result.stdout)
        self.assertNotIn("DO_NOT_LEAK", result.stdout)
        self.assertNotIn("alice:secret", result.stdout)
        self.assertNotIn("token:abc", result.stdout)

    def test_optional_missing_commands_warn_without_aborting(self):
        minimal = self.tmp / "minimal-bin"
        minimal.mkdir()
        for name in ("date", "uname", "id", "findmnt"):
            source = self.bin / name
            (minimal / name).write_bytes(source.read_bytes())
            (minimal / name).chmod(0o755)
        for name in ("awk", "sed"):
            source = pathlib.Path("/usr/bin") / name
            (minimal / name).symlink_to(source)
        result = self._run(extra_path=minimal)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("SUMMARY: WARN", result.stdout)
        self.assertIn("dpkg-query", result.stdout)

    def test_only_read_only_system_commands_are_invoked(self):
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.log.read_text(encoding="utf-8").splitlines()
        self.assertTrue(any(x.startswith("systemctl list-unit-files ") for x in calls))
        self.assertTrue(any(x.startswith("nft list ruleset") for x in calls))
        self.assertFalse(any(x.startswith("apt ") for x in calls))
        self.assertFalse(any(x.startswith("systemctl enable") for x in calls))
        self.assertFalse(any(x.startswith("systemctl start") for x in calls))
        self.assertFalse(any(x.startswith("iptables -A") for x in calls))
        self.assertFalse(any(x.startswith("nft add") for x in calls))
        self.assertFalse(any(x.startswith("ufw enable") for x in calls))
        self.assertFalse(any(x.startswith("apt ") or x.startswith("apt-get ") or x.startswith("dpkg ") for x in calls))

    def test_refuses_to_overwrite_existing_report(self):
        output = self.tmp / "existing.txt"
        output.write_text("keep this", encoding="utf-8")
        result = self._run(args=("--output", str(output)))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(output.read_text(encoding="utf-8"), "keep this")

    def test_rejects_unknown_options(self):
        result = self._run(args=("--apply-hardening",))
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown argument", result.stderr)

    def test_output_option_creates_restricted_report_file(self):
        output = self.tmp / "audit.txt"
        result = self._run(args=("--output", str(output)))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(output.is_file())
        self.assertEqual(output.stat().st_mode & 0o777, 0o600)
        self.assertIn("Qeltrion Read-Only System Audit", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
