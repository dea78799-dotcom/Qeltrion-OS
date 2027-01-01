import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts/qeltrion-boot-validation"
SCREENSHOT = ROOT / "scripts/qeltrion-verify-screenshot"
DESKTOP = ROOT / "scripts/qeltrion-desktop-validation"
LIVE_CONFIG = ROOT / "build/live/auto/config"


class BootValidationContractTests(unittest.TestCase):
    def _run_fake_qemu(self, mode, ready=True, timeout="5", uefi=False):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = pathlib.Path(temporary.name)
        fake_bin = root / "bin"
        fake_bin.mkdir()
        qemu = fake_bin / "qemu-system-x86_64"
        qemu.write_text(
            "#!/bin/sh\n"
            "serial=\n"
            "while [ \"$#\" -gt 0 ]; do\n"
            "  if [ \"$1\" = \"-serial\" ]; then serial=${2#file:}; shift 2; else shift; fi\n"
            "done\n"
            "if [ \"$QELTRION_FAKE_READY\" = \"1\" ]; then printf 'Started Serial Getty on ttyS0\\n' > \"$serial\"; fi\n"
            "exec sleep 30\n",
            encoding="utf-8",
        )
        qemu.chmod(0o755)
        fake_sleep = fake_bin / "sleep"
        fake_sleep.write_text(
            "#!/bin/sh\n"
            "printf '%s\\n' \"$1\" >> \"$QELTRION_FAKE_SLEEP_LOG\"\n"
            "if [ \"$1\" = \"30\" ]; then exec /usr/bin/sleep \"$@\"; fi\n",
            encoding="utf-8",
        )
        fake_sleep.chmod(0o755)
        fake_socat = fake_bin / "socat"
        fake_socat.write_text(
            "#!/bin/sh\n"
            "cat >/dev/null\n"
            "printf 'sendkey ret\\n' >> \"$QELTRION_FAKE_SOCAT_LOG\"\n",
            encoding="utf-8",
        )
        fake_socat.chmod(0o755)
        iso = root / "live.iso"
        iso.write_bytes(b"fake ISO fixture")
        evidence = root / "evidence"
        env = os.environ.copy()
        env.update({
            "PATH": f"{fake_bin}:/usr/bin:/bin",
            "QELTRION_FAKE_READY": "1" if ready else "0",
            "QELTRION_BOOT_TIMEOUT_SECONDS": timeout,
            "QELTRION_BOOT_MENU_DELAY_SECONDS": "0",
            "QELTRION_FAKE_SOCAT_LOG": str(evidence / "socat.log"),
            "QELTRION_FAKE_SLEEP_LOG": str(evidence / "sleep.log"),
        })
        if uefi:
            code = root / "OVMF_CODE.fd"
            variables = root / "OVMF_VARS.fd"
            code.write_bytes(b"OVMF CODE fixture")
            variables.write_bytes(b"OVMF VARS fixture")
            env["QELTRION_OVMF_CODE"] = str(code)
            env["QELTRION_OVMF_VARS"] = str(variables)
        result = subprocess.run(
            ["sh", str(RUNNER), mode, str(iso), str(evidence)],
            env=env,
            text=True,
            capture_output=True,
            timeout=10,
        )
        return result, evidence

    def test_bios_runner_records_pass_only_after_guest_serial_readiness(self):
        result, evidence = self._run_fake_qemu("bios")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("status=PASS", (evidence / "result.txt").read_text())
        command = (evidence / "qemu-command.txt").read_text()
        self.assertIn("-cdrom", command)
        self.assertIn("-boot", command)
        self.assertIn("-vnc", command)
        self.assertIn("-monitor", command)
        self.assertNotIn("-kernel", command)
        self.assertNotIn("-initrd", command)
        self.assertIn("key=ret", (evidence / "firmware-input.txt").read_text())
        self.assertIn("sendkey ret", (evidence / "socat.log").read_text())

    def test_bios_runner_records_failure_when_guest_never_becomes_ready(self):
        result, evidence = self._run_fake_qemu("bios", ready=False, timeout="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("status=FAIL", (evidence / "result.txt").read_text())

    def test_uefi_runner_copies_vars_and_records_guest_readiness(self):
        result, evidence = self._run_fake_qemu("uefi", uefi=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("status=PASS", (evidence / "result.txt").read_text())
        sleep_delays = (evidence / "sleep.log").read_text().splitlines()
        self.assertIn("20", sleep_delays, "UEFI must wait for OVMF/GRUB menu initialization before sending Enter")
        self.assertEqual((evidence / "OVMF_VARS.fd").read_bytes(), b"OVMF VARS fixture")
        self.assertIn("key=ret", (evidence / "firmware-input.txt").read_text())
        command = (evidence / "qemu-command.txt").read_text()
        self.assertIn("if=pflash,format=raw,readonly=on", command)
        self.assertIn("if=pflash,format=raw,file=", command)
        self.assertIn("-vnc", command)
        self.assertIn("-monitor", command)
        self.assertNotIn("-kernel", command)
        self.assertNotIn("-initrd", command)
    def test_firmware_menu_selection_is_explicit_and_recorded(self):
        source = RUNNER.read_text()
        self.assertIn("sendkey ret", source)
        self.assertIn("QELTRION_BOOT_MENU_DELAY_SECONDS", source)
        self.assertIn("firmware-input.txt", source)
        selection_block = source.split("# OVMF needs more time to load GRUB", 1)[1].split("capture_screenshot()", 1)[0]
        self.assertIn("sendkey ret", selection_block)
        self.assertIn('if [ "$FIRMWARE_MODE" = "uefi" ]; then', selection_block)
        self.assertNotIn("if [ \"$MODE\" != desktop ]; then", selection_block)

    def test_bios_mode_boots_the_iso_through_firmware(self):
        source = RUNNER.read_text()
        self.assertIn('-machine pc,accel=tcg -cdrom "$ISO" -boot order=d', source)
        self.assertNotIn("-kernel", source)
        self.assertNotIn("-initrd", source)
        self.assertIn("QELTRION_BOOT_TIMEOUT_SECONDS", source)
        self.assertIn("serial.log", source)

    def test_uefi_mode_uses_ovmf_pflash_and_a_private_vars_copy(self):
        source = RUNNER.read_text()
        self.assertIn("OVMF_CODE", source)
        self.assertIn("OVMF_VARS", source)
        self.assertIn("if=pflash,format=raw,readonly=on", source)
        self.assertIn('cp "$OVMF_VARS" "$EVIDENCE_DIR/OVMF_VARS.fd"', source)
        self.assertIn("q35,accel=tcg", source)

    def test_desktop_pass_is_not_the_lightdm_service_marker(self):
        source = RUNNER.read_text()
        self.assertIn("Started Light Display Manager", source)
        self.assertIn("greeter frame is diagnostic only", source)
        self.assertIn("QELTRION_DESKTOP_VALIDATION_PASS", source)
        self.assertIn("desktop-session", source)
        self.assertNotIn("PASS: LightDM service started", source)


    def test_greeter_screenshot_is_diagnostic_but_session_screenshot_is_required(self):
        source = RUNNER.read_text()
        self.assertIn("GREETER_CAPTURE_STATUS=NOT_CAPTURED", source)
        self.assertIn("GREETER_CAPTURE_ATTEMPTED=1", source)
        self.assertIn("if capture_screenshot desktop-greeter; then", source)
        self.assertNotIn("capture_screenshot desktop-greeter || fail", source)
        desktop_block = source.split('if grep -Fq \'QELTRION_DESKTOP_VALIDATION_PASS\'', 1)[1].split('elif grep -Eiq', 1)[0]
        self.assertIn("capture_screenshot desktop-session || fail", desktop_block)
        self.assertIn("greeter_screenshot=$GREETER_CAPTURE_STATUS", desktop_block)

    def test_screenshot_validator_rejects_invalid_or_blank_frames(self):
        source = SCREENSHOT.read_text()
        self.assertIn('b"P6"', source)
        self.assertIn("width < 320", source)
        self.assertIn("height < 200", source)
        self.assertIn("visually uniform", source)

    def test_screenshot_validator_accepts_nonuniform_ppm(self):
        with tempfile.TemporaryDirectory() as temporary:
            image = pathlib.Path(temporary) / "screen.ppm"
            pixels = bytes(component for index in range(320 * 200) for component in (index % 251, (index * 7) % 253, (index * 13) % 255))
            image.write_bytes(b"P6\n320 200\n255\n" + pixels)
            result = subprocess.run([sys.executable, str(SCREENSHOT), str(image)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_screenshot_validator_rejects_uniform_ppm(self):
        with tempfile.TemporaryDirectory() as temporary:
            image = pathlib.Path(temporary) / "blank.ppm"
            image.write_bytes(b"P6\n320 200\n255\n" + bytes((24, 24, 24)) * (320 * 200))
            result = subprocess.run([sys.executable, str(SCREENSHOT), str(image)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("uniform", result.stderr)
    def _run_greeter(self, serial_lines):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = pathlib.Path(temporary.name)
        fake_bin = root / "bin"
        fake_bin.mkdir()
        frame = root / "frame.ppm"
        pixels = bytes(component for index in range(320 * 200) for component in (index % 251, (index * 7) % 253, (index * 13) % 255))
        frame.write_bytes(b"P6\n320 200\n255\n" + pixels)
        serial_text = root / "serial.txt"
        serial_text.write_text("".join(line + "\n" for line in serial_lines), encoding="utf-8")
        scripts = {
            "qemu-system-x86_64": (
                "while [ \"$#\" -gt 0 ]; do\n"
                "  case \"$1\" in\n"
                "    -serial) serial=${2#file:}; shift 2 ;;\n"
                "    -monitor) monitor=${2#unix:}; : > \"${monitor%%,*}\"; shift 2 ;;\n"
                "    *) shift ;;\n"
                "  esac\n"
                "done\n"
                f"cat '{serial_text}' > \"$serial\"\n"
                "exec /usr/bin/sleep 30\n"
            ),
            "socat": (
                "read -r command argument\n"
                f"if [ \"$command\" = screendump ]; then cp '{frame}' \"$argument\"; fi\n"
            ),
            "sleep": "exit 0\n",
        }
        for name, body in scripts.items():
            path = fake_bin / name
            path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
            path.chmod(0o755)
        iso = root / "live.iso"
        iso.write_bytes(b"fake ISO fixture")
        evidence = root / "evidence"
        env = os.environ.copy()
        env.update({
            "PATH": f"{fake_bin}:/usr/bin:/bin",
            "QELTRION_BOOT_TIMEOUT_SECONDS": "200",
            "QELTRION_GREETER_GRACE_SECONDS": "3",
        })
        result = subprocess.run(
            ["sh", str(RUNNER), "greeter", str(iso), str(evidence)],
            env=env,
            text=True,
            capture_output=True,
            timeout=60,
        )
        return result, evidence

    def test_greeter_mode_passes_when_login_screen_stays(self):
        result, evidence = self._run_greeter(
            ["pam_unix(lightdm-greeter:session): session opened for user lightdm"]
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("status=PASS", (evidence / "result.txt").read_text())
        self.assertTrue((evidence / "login-screen.ppm").is_file())

    def test_greeter_mode_fails_on_autologin(self):
        result, evidence = self._run_greeter([
            "pam_unix(lightdm-greeter:session): session opened for user lightdm",
            "pam_unix(lightdm-autologin:session): session opened for user user",
        ])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("without asking", (evidence / "result.txt").read_text())

    def test_guest_desktop_check_covers_xorg_xfce_panel_and_terminal(self):
        source = DESKTOP.read_text()
        for token in ("xdpyinfo", "xfce4-session", "xfce4-panel", "lightdm", "xterm", "QELTRION_DESKTOP_VALIDATION_PASS"):
            self.assertIn(token, source)


    def test_desktop_validation_emits_start_marker_before_waiting_for_xfce(self):
        source = DESKTOP.read_text()
        self.assertIn('report "QELTRION_DESKTOP_VALIDATION_START"', source)
        self.assertLess(
            source.index('report "QELTRION_DESKTOP_VALIDATION_START"'),
            source.index('while [ "$elapsed" -lt "$TIMEOUT" ]'),
        )

    def test_desktop_runner_detects_missing_autostart_and_captures_diagnostics(self):
        source = RUNNER.read_text()
        self.assertIn("pam_unix(lightdm-autologin:session): session opened", source)
        self.assertIn("DESKTOP_AUTOSTART_GRACE_SECONDS", source)
        self.assertIn("QELTRION_DESKTOP_VALIDATION_START", source)
        self.assertIn("capture_screenshot desktop-autostart-failure", source)

    def test_desktop_timeout_captures_a_diagnostic_screenshot(self):
        source = RUNNER.read_text()
        self.assertIn("capture_screenshot desktop-timeout-screen", source)

    def test_desktop_validation_skips_duplicate_generic_firmware_boots(self):
        workflow = (ROOT / ".github/workflows/build-live-image.yml").read_text()
        self.assertIn('if test "$QELTRION_DESKTOP_VALIDATION" != "1"; then', workflow)
        self.assertIn("Desktop validation includes BIOS and UEFI boot coverage", workflow)

    def test_desktop_validation_script_and_autostart_are_verified_in_squashfs(self):
        workflow = (ROOT / ".github/workflows/build-live-image.yml").read_text()
        self.assertIn("usr/local/libexec/qeltrion-desktop-validation", workflow)
        self.assertIn("etc/xdg/autostart/qeltrion-desktop-validation.desktop", workflow)
        self.assertIn("cmp /workspace/scripts/qeltrion-desktop-validation", workflow)

    def test_desktop_uefi_mode_is_declared_with_ovmf_and_guest_validation(self):
        source = RUNNER.read_text()
        workflow = (ROOT / ".github/workflows/build-live-image.yml").read_text()
        self.assertIn("desktop-uefi", source)
        self.assertIn("FIRMWARE_MODE=uefi", source)
        self.assertIn("DESKTOP_MODE=1", source)
        self.assertIn("OVMF_CODE", source)
        self.assertIn("QELTRION_DESKTOP_VALIDATION_PASS", source)
        self.assertIn("desktop-uefi", workflow)


    def _run_desktop_session_with_service_stub(self, failed_action=None, passwordless_sudo=False, network_down=False):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = pathlib.Path(temporary.name)
        fake_bin = root / "bin"
        fake_bin.mkdir()
        log = root / "desktop-validation.log"
        service_log = root / "services.log"

        for command in ("xdpyinfo", "pgrep"):
            stub = fake_bin / command
            stub.write_text("""#!/bin/sh
exit 0
""", encoding="utf-8")
            stub.chmod(0o755)

        for name, body in (
            ("id", "echo 'user sudo'"),
            ("sudo", "exit 0" if passwordless_sudo else "exit 1"),
            ("systemctl", "exit 3" if network_down else "exit 0"),
            ("firefox-esr", "exit 0"),
            ("gsettings", "echo \"['xkb:us::eng', 'Unikey']\""),
            ("wpctl", "exit 0"),
        ):
            stub = fake_bin / name
            stub.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
            stub.chmod(0o755)

        logger = fake_bin / "logger"
        logger.write_text("""#!/bin/sh
printf '%s\n' "$*" >> "$QELTRION_TEST_LOG"
""", encoding="utf-8")
        logger.chmod(0o755)

        services = fake_bin / "qeltrion-services"
        services.write_text("""#!/bin/sh
printf '%s\n' "$1" >> "$QELTRION_TEST_SERVICES_LOG"
[ "$QELTRION_TEST_SERVICES_FAIL" != "$1" ] || exit 9
case "$1" in
  status) printf 'System state: degraded\n' ;;
  list) printf 'ssh.service\n' ;;
  failed) exit 0 ;;
  *) exit 2 ;;
esac
""", encoding="utf-8")
        services.chmod(0o755)

        xterm = fake_bin / "xterm"
        xterm.write_text("""#!/bin/sh
while [ "$#" -gt 0 ] && [ "$1" != "-e" ]; do shift; done
[ "$1" = "-e" ] || exit 2
printf 'terminal-ok\n' > /tmp/qeltrion-terminal-launch.ok
""", encoding="utf-8")
        xterm.chmod(0o755)

        proof = pathlib.Path("/tmp/qeltrion-terminal-launch.ok")
        proof.unlink(missing_ok=True)
        self.addCleanup(lambda: proof.unlink(missing_ok=True))

        env = os.environ.copy()
        env.update({
            "PATH": f"{fake_bin}:/usr/bin:/bin",
            "DISPLAY": ":99",
            "LANG": "vi_VN.UTF-8",
            "QELTRION_DESKTOP_SESSION_TIMEOUT_SECONDS": "1",
            "QELTRION_TEST_LOG": str(log),
            "QELTRION_TEST_SERVICES_LOG": str(service_log),
            "QELTRION_TEST_SERVICES_FAIL": failed_action or "",
        })
        result = subprocess.run(
            ["/bin/sh", str(DESKTOP)],
            env=env,
            text=True,
            capture_output=True,
            timeout=10,
        )
        log_text = log.read_text(encoding="utf-8") if log.exists() else ""
        service_calls = service_log.read_text(encoding="utf-8").splitlines() if service_log.exists() else []
        return result, log_text, service_calls

    def test_desktop_session_validates_systemd_status_units_and_failed_units(self):
        result, log, service_calls = self._run_desktop_session_with_service_stub()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(service_calls, ["status", "list", "failed"])
        self.assertIn("QELTRION_DESKTOP_SERVICES_PASS", log)
        self.assertIn("QELTRION_DESKTOP_VALIDATION_PASS", log)

    def test_desktop_session_fails_when_sudo_needs_no_password(self):
        result, log, service_calls = self._run_desktop_session_with_service_stub(passwordless_sudo=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(service_calls, [])
        self.assertIn("sudo works without a password", log)

    def test_desktop_session_fails_when_service_inventory_cannot_be_read(self):
        result, log, service_calls = self._run_desktop_session_with_service_stub("list")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(service_calls, ["status", "list"])
        self.assertIn("QELTRION_DESKTOP_VALIDATION_FAIL", log)
        self.assertNotIn("QELTRION_DESKTOP_SERVICES_PASS", log)

    def test_desktop_session_fails_when_network_manager_is_down(self):
        result, log, service_calls = self._run_desktop_session_with_service_stub(network_down=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(service_calls, [])
        self.assertIn("NetworkManager is not running", log)
        self.assertNotIn("QELTRION_DESKTOP_DAILY_USE_PASS", log)

    def test_live_config_has_serial_console_and_ci_only_autologin(self):
        source = LIVE_CONFIG.read_text()
        self.assertIn("--bootappend-live", source)
        self.assertIn("console=ttyS0,115200n8", source)
        self.assertIn('if [ "$DESKTOP_VALIDATION" = "1" ]', source)
        self.assertIn("DESKTOP_VALIDATION_AUTOLOGIN_DEST", source)

    def test_ci_desktop_validation_dependencies_are_separate_from_desktop(self):
        source = RUNNER.read_text()
        workflow = (ROOT / ".github/workflows/build-live-image.yml").read_text()
        desktop_packages = (ROOT / "build/variants/desktop/package-list.txt").read_text()
        validation_packages = (ROOT / "build/desktop-validation/package-list.txt").read_text()
        self.assertIn(" cp ps socat; do", source)
        self.assertIn("                procps \\", workflow)
        for package in ("x11-utils", "procps", "xterm"):
            self.assertIn(package, validation_packages.splitlines())
            self.assertNotIn(package, desktop_packages.splitlines())


if __name__ == "__main__":
    unittest.main()
