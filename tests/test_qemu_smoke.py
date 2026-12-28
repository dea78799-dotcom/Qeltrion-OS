import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qemu-smoke.sh"


class QemuBootSmokeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.tmp = pathlib.Path(self.temp.name)
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.kernel = self.tmp / "qeltrion-arm64.elf"
        self.kernel.write_bytes(b"test ELF placeholder")
        self.qemu = self.bin / "qemu-system-aarch64"

    def write_qemu(self, body):
        self.qemu.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
        self.qemu.chmod(0o755)

    def run_smoke(self, kernel=None):
        env = os.environ.copy()
        env["QEMU_BIN"] = str(self.qemu)
        env["TIMEOUT_SECONDS"] = "1"
        return subprocess.run(
            ["/bin/sh", str(SCRIPT), str(kernel or self.kernel)],
            text=True,
            capture_output=True,
            env=env,
            timeout=5,
            check=False,
        )

    def test_passes_when_exact_boot_marker_is_seen_before_timeout(self):
        self.write_qemu('printf "%s\\n" "QELTRION_BOOT_OK"\nexec sleep 5')
        result = self.run_smoke()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: Qeltrion ARM64 boot marker observed", result.stdout)

    def test_accepts_serial_crlf_line_endings(self):
        self.write_qemu('printf "QELTRION_BOOT_OK\\\\r\\\\n"\\nexec sleep 5')
        result = self.run_smoke()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: Qeltrion ARM64 boot marker observed", result.stdout)

    def test_fails_when_qemu_never_emits_boot_marker(self):
        self.write_qemu('printf "%s\\n" "Qeltrion kernel started"\nexec sleep 5')
        result = self.run_smoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("without reaching QELTRION_BOOT_OK", result.stderr)

    def test_rejects_marker_that_is_only_a_substring(self):
        self.write_qemu('printf "%s\\n" "NOT_QELTRION_BOOT_OK"\nexec sleep 5')
        result = self.run_smoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("without reaching QELTRION_BOOT_OK", result.stderr)

    def test_rejects_missing_kernel_before_starting_qemu(self):
        marker = self.tmp / "qemu-was-started"
        self.write_qemu(f'printf "called\\n" > "{marker}"')
        missing = self.tmp / "missing.elf"
        result = self.run_smoke(kernel=missing)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("kernel ELF not found", result.stderr)
        self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main()
