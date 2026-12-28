import importlib.util
import pathlib
import socket
import sys
import tempfile
import threading
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "qeltrion-boot-validation.py"
SPEC = importlib.util.spec_from_file_location("qeltrion_boot_validation", SCRIPT)
boot = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = boot
SPEC.loader.exec_module(boot)


class BootValidationUnitTests(unittest.TestCase):
    def test_el_torito_report_detects_bios_and_uefi_platforms(self):
        report = """
El Torito catalog : 18  1
El Torito boot img :  1  0x000000  BIOS  y  none  0x00  0x00
El Torito boot img :  2  0x000000  UEFI  y  none  0x00  0x00
"""
        self.assertEqual(
            boot.parse_eltorito_platforms(report),
            {"bios": True, "uefi": True},
        )

    def test_el_torito_report_does_not_infer_uefi_from_bios_only(self):
        report = "El Torito boot img : 1 0x000000 BIOS y none 0x00 0x00"
        self.assertEqual(
            boot.parse_eltorito_platforms(report),
            {"bios": True, "uefi": False},
        )

    def test_serial_login_marker_is_required_for_boot_pass(self):
        status, _ = boot.classify_boot_result(
            "systemd[1]: Started Serial Getty on ttyS0.",
            qemu_exit_code=None,
            timed_out=False,
        )
        self.assertEqual(status, "PASS")

    def test_kernel_banner_alone_is_not_a_boot_pass(self):
        status, _ = boot.classify_boot_result(
            "Linux version 6.x Debian",
            qemu_exit_code=None,
            timed_out=False,
        )
        self.assertEqual(status, "INCONCLUSIVE")

    def test_timeout_without_readiness_is_inconclusive(self):
        status, reason = boot.classify_boot_result(
            "GRUB loading.", qemu_exit_code=None, timed_out=True
        )
        self.assertEqual(status, "INCONCLUSIVE")
        self.assertIn("timeout", reason.lower())

    def test_kernel_panic_is_a_failure(self):
        status, _ = boot.classify_boot_result(
            "Kernel panic - not syncing: VFS failure",
            qemu_exit_code=None,
            timed_out=False,
        )
        self.assertEqual(status, "FAIL")

    def test_qemu_exit_before_login_is_a_failure(self):
        status, reason = boot.classify_boot_result(
            "Booting from DVD...", qemu_exit_code=1, timed_out=False
        )
        self.assertEqual(status, "FAIL")
        self.assertIn("exit", reason.lower())

    def test_bios_command_uses_iso_boot_and_never_direct_kernel(self):
        command = boot.build_qemu_command(
            "bios", "/tmp/live.iso", "/tmp/serial.log", "/tmp/monitor.sock"
        )
        self.assertIn("-cdrom", command)
        self.assertIn("-boot", command)
        self.assertNotIn("-kernel", command)
        self.assertNotIn("-initrd", command)
        self.assertTrue(any("monitor.sock" in value for value in command))

    def test_uefi_command_attaches_code_and_writable_vars(self):
        command = boot.build_qemu_command(
            "uefi",
            "/tmp/live.iso",
            "/tmp/serial.log",
            "/tmp/monitor.sock",
            ovmf_code="/usr/share/OVMF/OVMF_CODE.fd",
            ovmf_vars="/tmp/OVMF_VARS.fd",
        )
        self.assertIn("-cdrom", command)
        self.assertIn("-drive", command)
        self.assertTrue(any("OVMF_CODE.fd" in value for value in command))
        self.assertTrue(any("OVMF_VARS.fd" in value for value in command))
        self.assertNotIn("-kernel", command)
        self.assertNotIn("-initrd", command)

    def test_ovmf_code_and_vars_are_selected_as_a_matching_pair(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            code = root / "OVMF_CODE_4M.fd"
            variables = root / "OVMF_VARS_4M.fd"
            code.write_bytes(b"code")
            variables.write_bytes(b"vars")
            self.assertEqual(
                boot.find_ovmf_pair([root]),
                (code, variables),
            )

    def test_desktop_lightdm_marker_never_becomes_graphical_pass(self):
        report = boot.desktop_evidence_summary(
            ["Started Light Display Manager."],
            [pathlib.Path("desktop-screen.ppm")],
        )
        self.assertIn("INCONCLUSIVE", report)
        self.assertIn("LightDM service-start", report)
        self.assertIn("not proof", report.lower())

    def test_exit_code_distinguishes_fail_from_inconclusive(self):
        self.assertEqual(boot.validation_exit_code(["PASS", "PASS"]), 0)
        self.assertEqual(boot.validation_exit_code(["PASS", "INCONCLUSIVE"]), 2)
        self.assertEqual(boot.validation_exit_code(["INCONCLUSIVE", "FAIL"]), 1)

    def test_hmp_screendump_validates_ppm_if_monitor_wording_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            monitor = root / "monitor.sock"
            image_path = root / "screen.ppm"
            server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            server.bind(str(monitor))
            server.listen(1)

            def serve():
                connection, _ = server.accept()
                with connection:
                    connection.sendall(b"(qemu) ")
                    command = b""
                    while not command.endswith(b"\n"):
                        command += connection.recv(1024)
                    target = command.decode("utf-8").split('"')[1]
                    pathlib.Path(target).write_bytes(b"P6\\n2 2\\n255\\n" + bytes(range(12)))
                    connection.sendall(b"Screenshot saved\n(qemu) ")
                server.close()

            thread = threading.Thread(target=serve, daemon=True)
            thread.start()
            self.assertTrue(boot.capture_screendump(monitor, image_path, timeout=2))
            thread.join(timeout=2)
            self.assertTrue(image_path.is_file())
            self.assertGreater(image_path.stat().st_size, 16)

    def test_hmp_send_monitor_command_can_confirm_boot_menu(self):
        with tempfile.TemporaryDirectory() as directory:
            monitor = pathlib.Path(directory) / "monitor.sock"
            received = []
            server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            server.bind(str(monitor))
            server.listen(1)

            def serve():
                connection, _ = server.accept()
                with connection:
                    connection.sendall(b"(qemu) ")
                    command = b""
                    while not command.endswith(b"\n"):
                        command += connection.recv(1024)
                    received.append(command.decode("utf-8").strip())
                    connection.sendall(b"(qemu) ")
                server.close()

            thread = threading.Thread(target=serve, daemon=True)
            thread.start()
            self.assertTrue(boot.send_monitor_command(monitor, "sendkey ret 100", timeout=2))
            thread.join(timeout=2)
            self.assertEqual(received, ["sendkey ret 100"])

    def test_monitor_commands_reject_multiline_input(self):
        self.assertFalse(boot.send_monitor_command("/tmp/not-used.sock", "sendkey ret\nquit"))


if __name__ == "__main__":
    unittest.main()
