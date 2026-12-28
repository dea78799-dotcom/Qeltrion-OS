import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts/qeltrion-boot-validation"
SCREENSHOT = ROOT / "scripts/qeltrion-verify-screenshot"
DESKTOP = ROOT / "scripts/qeltrion-desktop-validation"
LIVE_CONFIG = ROOT / "build/live/auto/config"


class BootValidationContractTests(unittest.TestCase):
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
        self.assertIn("only schedules a screenshot", source)
        self.assertIn("QELTRION_DESKTOP_VALIDATION_PASS", source)
        self.assertIn("desktop-session", source)
        self.assertNotIn("PASS: LightDM service started", source)

    def test_screenshot_validator_rejects_invalid_or_blank_frames(self):
        source = SCREENSHOT.read_text()
        self.assertIn('b"P6"', source)
        self.assertIn("width < 320", source)
        self.assertIn("height < 200", source)
        self.assertIn("visually uniform", source)

    def test_guest_desktop_check_covers_xorg_xfce_panel_and_terminal(self):
        source = DESKTOP.read_text()
        for token in ("xdpyinfo", "xfce4-session", "xfce4-panel", "lightdm", "xterm", "QELTRION_DESKTOP_VALIDATION_PASS"):
            self.assertIn(token, source)

    def test_live_config_has_serial_console_and_ci_only_autologin(self):
        source = LIVE_CONFIG.read_text()
        self.assertIn("--bootappend-live", source)
        self.assertIn("console=ttyS0,115200n8", source)
        self.assertIn('if [ "$DESKTOP_VALIDATION" = "1" ]', source)
        self.assertIn("DESKTOP_VALIDATION_AUTOLOGIN_DEST", source)

    def test_host_process_monitor_dependency_is_declared(self):
        source = RUNNER.read_text()
        workflow = (ROOT / ".github/workflows/build-live-image.yml").read_text()
        desktop_packages = (ROOT / "build/variants/desktop/package-list.txt").read_text()
        self.assertIn(" cp ps; do", source)
        self.assertIn("                procps \\", workflow)
        self.assertIn("procps", desktop_packages)


if __name__ == "__main__":
    unittest.main()
