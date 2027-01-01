import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

SOURCE_ROOT = pathlib.Path(__file__).resolve().parents[1]


class LiveBuildConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = pathlib.Path(self.temp.name) / "repo"
        shutil.copytree(SOURCE_ROOT / "build", self.repo / "build")
        shutil.copytree(SOURCE_ROOT / "scripts", self.repo / "scripts")
        self.bin = pathlib.Path(self.temp.name) / "bin"
        self.bin.mkdir()
        lb = self.bin / "lb"
        lb.write_text(
            "#!/bin/sh\nprintf '%s\\n' \"$*\" > \"$LB_ARGS\"\n",
            encoding="utf-8",
        )
        lb.chmod(0o755)
        self.env = os.environ.copy()
        self.env["PATH"] = str(self.bin) + os.pathsep + self.env.get("PATH", "")
        self.env["LB_ARGS"] = str(pathlib.Path(self.temp.name) / "lb-args.txt")

    def _run_config(self):
        script = self.repo / "build/live/auto/config"
        return subprocess.run(
            ["sh", str(script)],
            cwd=script.parent.parent,
            env=self.env,
            text=True,
            capture_output=True,
        )

    def _boot_append(self):
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        return pathlib.Path(self.env["LB_ARGS"]).read_text(encoding="utf-8")

    def test_default_image_requires_sudo_password_and_has_no_graphical_autologin(self):
        self.env.pop("QELTRION_BOOT_VALIDATION_SERIAL_CONSOLE", None)
        arguments = self._boot_append()
        self.assertIn("live-config.nocomponents=sudo,policykit", arguments)
        self.assertIn("live-config.nox11autologin", arguments)
        self.assertIn(",bluetooth,sudo", arguments)
        self.assertNotIn("console=ttyS0", arguments)
        self.assertNotIn("forward_to_console", arguments)

    def test_boot_validation_image_adds_the_serial_console(self):
        self.env["QELTRION_BOOT_VALIDATION_SERIAL_CONSOLE"] = "1"
        arguments = self._boot_append()
        self.assertIn("console=ttyS0,115200n8", arguments)
        self.assertIn("live-config.nocomponents=sudo,policykit", arguments)

    def test_desktop_image_is_vietnamese_with_firmware_and_unikey(self):
        self.env["QELTRION_DESKTOP_VARIANT"] = "1"
        arguments = self._boot_append()
        self.assertIn("--archive-areas main non-free-firmware", arguments)
        self.assertIn("live-config.locales=vi_VN.UTF-8,en_US.UTF-8", arguments)
        config = self.repo / "build/live/config"
        self.assertTrue((config / "includes.chroot/usr/share/glib-2.0/schemas/90_qeltrion-ibus.gschema.override").is_file())
        self.assertTrue((config / "hooks/live/0200-qeltrion-desktop-schemas.hook.chroot").stat().st_mode & 0o111)

    def test_console_image_keeps_main_archive_only(self):
        arguments = self._boot_append()
        self.assertNotIn("non-free", arguments)
        self.assertNotIn("live-config.locales", arguments)

    def test_console_build_removes_stale_desktop_package_manifest(self):
        staged = (
            self.repo
            / "build/live/config/package-lists/0100-qeltrion-desktop.list.chroot"
        )
        staged.parent.mkdir(parents=True, exist_ok=True)
        staged.write_text("stale-desktop-package\\n", encoding="utf-8")
        validation_staged = (
            self.repo
            / "build/live/config/package-lists/0200-qeltrion-desktop-validation.list.chroot"
        )
        validation_staged.parent.mkdir(parents=True, exist_ok=True)
        validation_staged.write_text("stale-validation-package\\n", encoding="utf-8")
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(staged.exists())
        self.assertFalse(validation_staged.exists())

    def test_desktop_variant_stages_its_separate_package_manifest(self):
        self.env["QELTRION_DESKTOP_VARIANT"] = "1"
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.repo / "build/variants/desktop/package-list.txt"
        staged = (
            self.repo
            / "build/live/config/package-lists/0100-qeltrion-desktop.list.chroot"
        )
        self.assertTrue(staged.is_file())
        self.assertEqual(
            staged.read_text(encoding="utf-8"),
            source.read_text(encoding="utf-8"),
        )

    def test_desktop_validation_stages_ci_only_package_manifest(self):
        self.env["QELTRION_DESKTOP_VARIANT"] = "1"
        self.env["QELTRION_DESKTOP_VALIDATION"] = "1"
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.repo / "build/desktop-validation/package-list.txt"
        staged = (
            self.repo
            / "build/live/config/package-lists/0200-qeltrion-desktop-validation.list.chroot"
        )
        self.assertTrue(staged.is_file())
        self.assertEqual(
            staged.read_text(encoding="utf-8"),
            source.read_text(encoding="utf-8"),
        )
        desktop_manifest = (
            self.repo / "build/live/config/package-lists/0100-qeltrion-desktop.list.chroot"
        ).read_text(encoding="utf-8").splitlines()
        for package in ("x11-utils", "procps", "xterm"):
            self.assertNotIn(package, desktop_manifest)

    def test_regular_desktop_build_removes_stale_ci_only_package_manifest(self):
        self.env["QELTRION_DESKTOP_VARIANT"] = "1"
        self.env["QELTRION_DESKTOP_VALIDATION"] = "0"
        staged = (
            self.repo
            / "build/live/config/package-lists/0200-qeltrion-desktop-validation.list.chroot"
        )
        staged.parent.mkdir(parents=True, exist_ok=True)
        staged.write_text("stale-ci-package\n", encoding="utf-8")
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(staged.exists())

    def test_desktop_validation_fails_when_ci_package_manifest_is_missing(self):
        self.env["QELTRION_DESKTOP_VARIANT"] = "1"
        self.env["QELTRION_DESKTOP_VALIDATION"] = "1"
        source = self.repo / "build/desktop-validation/package-list.txt"
        source.unlink(missing_ok=True)
        result = self._run_config()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("desktop validation package manifest", result.stderr.lower())

    def test_invalid_desktop_variant_value_is_rejected(self):
        self.env["QELTRION_DESKTOP_VARIANT"] = "yes"
        result = self._run_config()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("QELTRION_DESKTOP_VARIANT", result.stderr)

    def test_desktop_variant_fails_when_package_manifest_is_missing(self):
        self.env["QELTRION_DESKTOP_VARIANT"] = "1"
        source = self.repo / "build/variants/desktop/package-list.txt"
        source.unlink(missing_ok=True)
        result = self._run_config()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("desktop package manifest", result.stderr.lower())

    def test_auto_config_installs_audit_into_live_chroot_includes(self):
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        included = (
            self.repo
            / "build/live/config/includes.chroot/usr/local/bin/qeltrion-audit"
        )
        self.assertTrue(included.is_file())
        self.assertEqual(
            included.read_text(encoding="utf-8"),
            (self.repo / "scripts/qeltrion-audit").read_text(encoding="utf-8"),
        )
        self.assertTrue(included.stat().st_mode & 0o111)

    def test_auto_config_fails_when_audit_source_is_missing(self):
        (self.repo / "scripts/qeltrion-audit").unlink()
        result = self._run_config()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("audit", result.stderr.lower())

    def test_auto_config_fails_when_identity_source_is_missing(self):
        (self.repo / "scripts/qeltrion-identity").unlink()
        result = self._run_config()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("identity", result.stderr.lower())

    def test_auto_config_fails_when_time_source_is_missing(self):
        (self.repo / "scripts/qeltrion-time").unlink()
        result = self._run_config()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("time", result.stderr.lower())

    def test_auto_config_installs_executable_identity_hook_and_brands_iso(self):
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)

        source = self.repo / "scripts/qeltrion-identity"
        installed = (
            self.repo
            / "build/live/config/hooks/live/0100-qeltrion-identity.hook.chroot"
        )
        self.assertTrue(installed.is_file())
        self.assertEqual(
            installed.read_text(encoding="utf-8"),
            source.read_text(encoding="utf-8"),
        )
        self.assertTrue(installed.stat().st_mode & 0o111)

        arguments = pathlib.Path(self.env["LB_ARGS"]).read_text(encoding="utf-8")
        self.assertIn("--iso-application Qeltrion OS 0.1 Prototype", arguments)
        self.assertIn("--iso-publisher Qeltrion OS Project", arguments)
        self.assertIn("--iso-volume QELTRION_0_1", arguments)

    def test_auto_config_installs_executable_qeltrion_time_utility(self):
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.repo / "scripts/qeltrion-time"
        installed = (
            self.repo
            / "build/live/config/includes.chroot/usr/local/bin/qeltrion-time"
        )
        self.assertTrue(installed.is_file())
        self.assertEqual(
            installed.read_text(encoding="utf-8"),
            source.read_text(encoding="utf-8"),
        )
        self.assertTrue(installed.stat().st_mode & 0o111)


    def test_auto_config_installs_executable_battery_and_apps_tools(self):
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)

        for name in ("qeltrion-battery", "qeltrion-apps"):
            source = self.repo / "scripts" / name
            installed = (
                self.repo
                / "build/live/config/includes.chroot/usr/local/bin"
                / name
            )
            self.assertTrue(installed.is_file(), name)
            self.assertEqual(
                installed.read_text(encoding="utf-8"),
                source.read_text(encoding="utf-8"),
            )
            self.assertTrue(installed.stat().st_mode & 0o111, name)

    def test_auto_config_installs_executable_system_information(self):
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.repo / "scripts/qeltrion-info"
        installed = (
            self.repo
            / "build/live/config/includes.chroot/usr/local/bin/qeltrion-info"
        )
        self.assertTrue(installed.is_file())
        self.assertEqual(
            installed.read_text(encoding="utf-8"),
            source.read_text(encoding="utf-8"),
        )
        self.assertTrue(installed.stat().st_mode & 0o111)

    def test_auto_config_fails_when_system_information_source_is_missing(self):
        (self.repo / "scripts/qeltrion-info").unlink()
        result = self._run_config()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("system information", result.stderr.lower())

    def test_auto_config_installs_executable_process_inventory(self):
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.repo / "scripts/qeltrion-processes"
        installed = (
            self.repo
            / "build/live/config/includes.chroot/usr/local/bin/qeltrion-processes"
        )
        self.assertTrue(installed.is_file())
        self.assertEqual(
            installed.read_text(encoding="utf-8"),
            source.read_text(encoding="utf-8"),
        )
        self.assertTrue(installed.stat().st_mode & 0o111)

    def test_auto_config_fails_when_process_inventory_source_is_missing(self):
        (self.repo / "scripts/qeltrion-processes").unlink()
        result = self._run_config()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("process", result.stderr.lower())

    def test_auto_config_installs_executable_resource_monitor(self):
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.repo / "scripts/qeltrion-resources"
        installed = (
            self.repo
            / "build/live/config/includes.chroot/usr/local/bin/qeltrion-resources"
        )
        self.assertTrue(installed.is_file())
        self.assertEqual(
            installed.read_text(encoding="utf-8"),
            source.read_text(encoding="utf-8"),
        )
        self.assertTrue(installed.stat().st_mode & 0o111)

    def test_auto_config_fails_when_resource_monitor_source_is_missing(self):
        (self.repo / "scripts/qeltrion-resources").unlink()
        result = self._run_config()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("resource", result.stderr.lower())

    def test_auto_config_installs_executable_service_monitor(self):
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.repo / "scripts/qeltrion-services"
        installed = (
            self.repo
            / "build/live/config/includes.chroot/usr/local/bin/qeltrion-services"
        )
        self.assertTrue(installed.is_file())
        self.assertEqual(
            installed.read_text(encoding="utf-8"),
            source.read_text(encoding="utf-8"),
        )
        self.assertTrue(installed.stat().st_mode & 0o111)

    def test_auto_config_fails_when_service_monitor_source_is_missing(self):
        (self.repo / "scripts/qeltrion-services").unlink()
        result = self._run_config()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("service monitor", result.stderr.lower())

    def test_auto_config_installs_executable_control_center(self):
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        source = self.repo / "scripts/qeltrion-control"
        installed = (
            self.repo
            / "build/live/config/includes.chroot/usr/local/bin/qeltrion-control"
        )
        self.assertTrue(installed.is_file())
        self.assertEqual(
            installed.read_text(encoding="utf-8"),
            source.read_text(encoding="utf-8"),
        )
        self.assertTrue(installed.stat().st_mode & 0o111)

    def test_auto_config_fails_when_battery_or_apps_source_is_missing(self):
        for name in ("qeltrion-battery", "qeltrion-apps"):
            with self.subTest(name=name):
                source = self.repo / "scripts" / name
                source.unlink()
                result = self._run_config()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(name.removeprefix("qeltrion-"), result.stderr.lower())
                source.write_text(
                    (SOURCE_ROOT / "scripts" / name).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
                source.chmod(0o755)


    def test_failed_build_still_uploads_diagnostic_artifacts(self):
        workflow = (SOURCE_ROOT / ".github/workflows/build-live-image.yml").read_text(encoding="utf-8")
        upload_step = workflow.split("      - name: Upload ISO and build evidence", 1)[1].split("\n      - name:", 1)[0]
        self.assertIn("if: always()", upload_step)
        self.assertIn("if-no-files-found: warn", upload_step)

    def test_bios_uefi_and_desktop_validations_run_independently(self):
        workflow = (SOURCE_ROOT / ".github/workflows/build-live-image.yml").read_text(encoding="utf-8")
        self.assertIn("BOOT_VALIDATION_FAILED=0", workflow)
        bios = workflow.split("Validating the ISO through legacy BIOS firmware", 1)[1].split("Validating the ISO through UEFI firmware", 1)[0]
        uefi = workflow.split("Validating the ISO through UEFI firmware", 1)[1].split("Validating the X.Org/Xfce desktop session", 1)[0]
        self.assertIn("if ! QELTRION_BOOT_TIMEOUT_SECONDS=180", bios)
        self.assertIn("if ! QELTRION_BOOT_TIMEOUT_SECONDS=180", uefi)
        self.assertIn("BOOT_VALIDATION_FAILED=1", bios)
        self.assertIn("BOOT_VALIDATION_FAILED=1", uefi)
        self.assertIn('if test "$BOOT_VALIDATION_FAILED" = "1"; then', workflow)
    def test_live_build_log_is_streamed_to_artifacts_before_qemu_validation(self):
        workflow = (SOURCE_ROOT / ".github/workflows/build-live-image.yml").read_text(encoding="utf-8")
        self.assertIn("lb build 2>&1 | tee build.log | tee /artifacts/build.log", workflow)
        bios_validation = workflow.index("Validating the ISO through legacy BIOS firmware")
        uefi_validation = workflow.index("Validating the ISO through UEFI firmware")
        self.assertLess(workflow.index("tee /artifacts/build.log"), bios_validation)
        self.assertLess(bios_validation, uefi_validation)
        self.assertIn('if: always()', workflow.split("      - name: Upload ISO and build evidence", 1)[1])



    def test_ci_desktop_validation_fixtures_are_staged_when_enabled(self):
        self.env["QELTRION_DESKTOP_VARIANT"] = "1"
        self.env["QELTRION_DESKTOP_VALIDATION"] = "1"
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)

        staged_sources = (
            (
                "scripts/qeltrion-desktop-validation",
                "build/live/config/includes.chroot/usr/local/libexec/qeltrion-desktop-validation",
            ),
            (
                "build/desktop-validation/50-qeltrion-validation-autologin.conf",
                "build/live/config/includes.chroot/etc/lightdm/lightdm.conf.d/50-qeltrion-validation-autologin.conf",
            ),
            (
                "build/desktop-validation/qeltrion-desktop-validation.desktop",
                "build/live/config/includes.chroot/etc/xdg/autostart/qeltrion-desktop-validation.desktop",
            ),
        )
        for source_path, staged_path in staged_sources:
            with self.subTest(staged_path=staged_path):
                source = self.repo / source_path
                staged = self.repo / staged_path
                self.assertTrue(staged.is_file(), staged_path)
                self.assertEqual(
                    staged.read_text(encoding="utf-8"),
                    source.read_text(encoding="utf-8"),
                )
        validator = (
            self.repo
            / "build/live/config/includes.chroot/usr/local/libexec/qeltrion-desktop-validation"
        )
        self.assertTrue(validator.stat().st_mode & 0o111)

    def test_regular_desktop_build_removes_stale_ci_validation_fixtures(self):
        staged_paths = (
            "build/live/config/includes.chroot/usr/local/libexec/qeltrion-desktop-validation",
            "build/live/config/includes.chroot/etc/lightdm/lightdm.conf.d/50-qeltrion-validation-autologin.conf",
            "build/live/config/includes.chroot/etc/xdg/autostart/qeltrion-desktop-validation.desktop",
        )
        for relative_path in staged_paths:
            staged = self.repo / relative_path
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_text("stale-ci-only-fixture\\n", encoding="utf-8")

        self.env["QELTRION_DESKTOP_VARIANT"] = "1"
        self.env["QELTRION_DESKTOP_VALIDATION"] = "0"
        result = self._run_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        for relative_path in staged_paths:
            with self.subTest(staged_path=relative_path):
                self.assertFalse((self.repo / relative_path).exists(), relative_path)

    def test_systemd_timesyncd_is_included_in_the_base_live_image(self):
        packages = (
            self.repo
            / "build/live/config/package-lists/live.list.chroot"
        ).read_text(encoding="utf-8").splitlines()
        self.assertIn("systemd-timesyncd", packages)


    def test_ci_runs_shell_validation_once_outside_python_matrix(self):
        workflow = (
            SOURCE_ROOT / ".github/workflows/ci.yml"
        ).read_text(encoding="utf-8")
        self.assertIn("python-tests:", workflow)
        self.assertIn("shell-validation:", workflow)
        self.assertIn('python-version: ["3.11", "3.12", "3.13"]', workflow)
        self.assertEqual(workflow.count("dash -n scripts/qeltrion-audit"), 1)

    def test_live_iso_workflow_caches_apt_packages_and_cancels_superseded_builds(self):
        workflow = (
            SOURCE_ROOT / ".github/workflows/build-live-image.yml"
        ).read_text(encoding="utf-8")
        self.assertIn("actions/cache@v4", workflow)
        self.assertIn("/var/cache/apt/archives", workflow)
        self.assertIn("cancel-in-progress: true", workflow)

    def test_live_iso_workflow_does_not_build_for_test_only_changes(self):
        workflow = (
            SOURCE_ROOT / ".github/workflows/build-live-image.yml"
        ).read_text(encoding="utf-8")
        paths = workflow.split("    paths:", 1)[1].split(
            "  workflow_dispatch:", 1
        )[0]
        self.assertNotIn("tests/", paths)
        self.assertIn("build/live/config/**", paths)

    def test_live_iso_workflow_records_build_phase_timings(self):
        workflow = (
            SOURCE_ROOT / ".github/workflows/build-live-image.yml"
        ).read_text(encoding="utf-8")
        for metric in (
            "apt_update_and_install_seconds",
            "live_build_seconds",
            "image_and_firmware_validation_seconds",
            "total_seconds",
        ):
            with self.subTest(metric=metric):
                self.assertIn(metric, workflow)



    def test_live_iso_workflow_persists_downloaded_packages_in_apt_cache(self):
        workflow = (
            SOURCE_ROOT / ".github/workflows/build-live-image.yml"
        ).read_text(encoding="utf-8")
        self.assertIn("APT::Keep-Downloaded-Packages=true", workflow)
        self.assertIn("ci/**", workflow.split("    branches:", 1)[1].split("    paths:", 1)[0])


    def test_workflow_exports_account_and_group_evidence_without_shadow(self):
        workflow = (SOURCE_ROOT / ".github/workflows/build-live-image.yml").read_text(encoding="utf-8")
        self.assertIn('unsquashfs -cat "$SQUASHFS" etc/passwd > /artifacts/ETC-PASSWD.txt', workflow)
        self.assertIn('unsquashfs -cat "$SQUASHFS" etc/group > /artifacts/ETC-GROUP.txt', workflow)
        self.assertIn('/artifacts/SUDOERS-POLICY-INVENTORY.txt', workflow)
        self.assertNotIn('unsquashfs -cat "$SQUASHFS" etc/shadow', workflow)

    def test_workflow_exports_permissions_for_qeltrion_utilities(self):
        workflow = (SOURCE_ROOT / ".github/workflows/build-live-image.yml").read_text(encoding="utf-8")
        self.assertRegex(
            workflow,
            r"""grep -E ["']qeltrion-\(audit\|identity\|time\|battery\|apps\|control\|info\|processes\|resources\|services\)["']""",
        )
        self.assertIn('/artifacts/FILE-PERMISSIONS.txt', workflow)


    def test_container_build_script_does_not_break_outer_single_quote(self):
        workflow = (SOURCE_ROOT / ".github/workflows/build-live-image.yml").read_text(encoding="utf-8")
        run_script = workflow.split("        run: |", 1)[1].split("\n      - name:", 1)[0]
        container_script = run_script.split("bash -Eeuo pipefail -c '", 1)[1].rsplit("\n            '", 1)[0]
        self.assertNotIn("'", container_script)

    def test_live_iso_workflow_restores_apt_cache_ownership_after_container_build(self):
        workflow = (
            SOURCE_ROOT / ".github/workflows/build-live-image.yml"
        ).read_text(encoding="utf-8")
        cleanup = workflow.split(
            "      - name: Prepare APT cache for Actions upload", 1
        )[1].split("      - name: Publish build timing summary", 1)[0]
        self.assertIn("if: always()", cleanup)
        self.assertIn('sudo rm -f "$cache_dir/lock"', cleanup)
        self.assertIn('sudo rm -rf "$cache_dir/partial"', cleanup)
        self.assertIn(
            'sudo chown -R "$(id -u):$(id -g)" "$cache_dir"', cleanup
        )


if __name__ == "__main__":
    unittest.main()
