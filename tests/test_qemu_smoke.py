import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qeltrion-qemu-smoke"


class QemuSmokeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.tmp = pathlib.Path(self.temp.name)
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.iso = self.tmp / "qeltrion.iso"
        self.iso.write_bytes(b"test-iso")
        self.log = self.tmp / "qemu-serial.log"
        self.qemu_args = self.tmp / "qemu-args.txt"

        xorriso = self.bin / "xorriso"
        xorriso.write_text(
            "#!/bin/sh\n"
            "while [ \"$#\" -gt 0 ]; do\n"
            "  if [ \"$1\" = \"-extract\" ]; then\n"
            "    source_path=$2\n"
            "    destination=$3\n"
            "    case \"$source_path\" in\n"
            "      /boot/grub/grub.cfg)\n"
            "        printf '%s\\n' 'linux /live/vmlinuz-test boot=live' "
            "'initrd /live/initrd-test' > \"$destination\"\n"
            "        ;;\n"
            "      *) printf 'fixture\\n' > \"$destination\" ;;\n"
            "    esac\n"
            "    shift 3\n"
            "  else\n"
            "    shift\n"
            "  fi\n"
            "done\n",
            encoding="utf-8",
        )
        xorriso.chmod(0o755)

    def _write_qemu(self, body):
        qemu = self.bin / "qemu-system-x86_64"
        qemu.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
        qemu.chmod(0o755)

    def _run(self, expect_lightdm=False):
        env = os.environ.copy()
        env["PATH"] = str(self.bin) + os.pathsep + env.get("PATH", "")
        env["QELTRION_QEMU_TIMEOUT_SECONDS"] = "2"
        env["QEMU_ARGS_FILE"] = str(self.qemu_args)
        if expect_lightdm:
            env["QELTRION_EXPECT_LIGHTDM"] = "1"
        return subprocess.run(
            ["/bin/sh", str(SCRIPT), str(self.iso), str(self.log)],
            text=True,
            capture_output=True,
            env=env,
            timeout=10,
            check=False,
        )

    def test_passes_after_serial_getty_marker_is_seen(self):
        self._write_qemu(
            "printf '%s\\n' 'systemd[1]: Started Serial Getty on ttyS0.'\n"
            "exec sleep 5"
        )
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS", result.stdout)
        self.assertIn("Serial Getty", self.log.read_text(encoding="utf-8"))


    def test_desktop_mode_does_not_pass_on_console_getty_alone(self):
        self._write_qemu(
            "printf '%s\\n' 'systemd[1]: Started Serial Getty on ttyS0.'\n"
            "exec sleep 5"
        )
        result = self._run(expect_lightdm=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("LightDM", result.stderr)

    def test_desktop_mode_passes_when_lightdm_service_starts(self):
        self._write_qemu(
            "printf '%s\\n' 'systemd[1]: Started Light Display Manager.'\n"
            "exec sleep 5"
        )
        result = self._run(expect_lightdm=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("LightDM", result.stdout)

    def test_desktop_mode_forwards_systemd_journal_to_serial_for_diagnostics(self):
        self._write_qemu(
            "printf '%s\\n' \"$@\" > \"$QEMU_ARGS_FILE\"\n"
            "printf '%s\\n' 'systemd[1]: Started Light Display Manager.'\n"
            "exec sleep 5"
        )
        result = self._run(expect_lightdm=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        arguments = self.qemu_args.read_text(encoding="utf-8")
        self.assertIn("systemd.journald.forward_to_console=1", arguments)
        self.assertIn("-vga", arguments)

    def test_fails_when_qemu_exits_before_readiness_marker(self):
        self._write_qemu("printf '%s\\n' 'Kernel panic - not syncing' >&2\nexit 1")
        result = self._run()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("did not reach the serial readiness marker", result.stderr)


if __name__ == "__main__":
    unittest.main()
