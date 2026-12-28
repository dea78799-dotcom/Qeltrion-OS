#!/usr/bin/env python3
"""Validate Qeltrion Live ISO boot through optical media using BIOS and UEFI.

No guest command is injected and no host disk is attached. Screenshots are QEMU
monitor PPM captures. A LightDM service marker is diagnostic only, never proof
that the graphical greeter or Xfce session is visible.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Sequence


READY_PATTERNS = (
    re.compile(r"Started Serial Getty on ttyS0", re.IGNORECASE),
    re.compile(r"ttyS0.*\blogin:\s*$", re.IGNORECASE | re.MULTILINE),
    re.compile(r"\bqeltrion login:\s*$", re.IGNORECASE | re.MULTILINE),
)
FATAL_PATTERNS = (
    re.compile(r"Kernel panic - not syncing", re.IGNORECASE),
    re.compile(r"VFS: Unable to mount root fs", re.IGNORECASE),
    re.compile(r"GRUB rescue>", re.IGNORECASE),
    re.compile(r"No bootable device", re.IGNORECASE),
    re.compile(r"Failed to boot", re.IGNORECASE),
    re.compile(r"error: no such partition", re.IGNORECASE),
)


@dataclass
class BootResult:
    mode: str
    status: str
    reason: str
    elapsed_seconds: float = 0.0
    qemu_exit_code: int | None = None
    serial_log: str = ""
    qemu_log: str = ""
    screenshots: tuple[str, ...] = ()


def parse_eltorito_platforms(report: str) -> dict[str, bool]:
    """Return firmware boot entries found in xorriso's El Torito report."""
    result = {"bios": False, "uefi": False}
    for line in report.splitlines():
        if "El Torito boot img" not in line:
            continue
        upper = line.upper()
        if re.search(r"\bBIOS\b", upper) or "PLATFORM_ID=0X00" in upper:
            result["bios"] = True
        if re.search(r"\bUEFI\b|\bEFI\b", upper) or "0XEF" in upper:
            result["uefi"] = True
    return result


def classify_boot_result(
    serial_log: str,
    qemu_exit_code: int | None,
    timed_out: bool,
) -> tuple[str, str]:
    """Classify evidence conservatively: only the Live login marker is PASS."""
    for pattern in FATAL_PATTERNS:
        if pattern.search(serial_log):
            return "FAIL", f"Fatal boot marker observed: {pattern.pattern}"
    if any(pattern.search(serial_log) for pattern in READY_PATTERNS):
        return "PASS", "Live serial login readiness marker observed."
    if qemu_exit_code is not None:
        return "FAIL", f"QEMU exited before the Live login marker (exit {qemu_exit_code})."
    if timed_out:
        return "INCONCLUSIVE", "Timeout reached without a serial login readiness marker."
    return "INCONCLUSIVE", "No serial login readiness marker has been observed yet."


def build_qemu_command(
    mode: str,
    iso_path: str | Path,
    serial_log: str | Path,
    monitor_socket: str | Path,
    *,
    ovmf_code: str | Path | None = None,
    ovmf_vars: str | Path | None = None,
    qemu_binary: str = "qemu-system-x86_64",
) -> list[str]:
    """Build a true optical-media boot command; intentionally never uses -kernel/-initrd."""
    if mode not in {"bios", "uefi"}:
        raise ValueError("mode must be 'bios' or 'uefi'")

    command = [
        qemu_binary,
        "-machine", "pc,accel=tcg",
        "-m", "2048",
        "-smp", "2",
        "-boot", "order=d,menu=on",
    ]

    if mode == "uefi":
        if not ovmf_code or not ovmf_vars:
            raise ValueError("UEFI mode requires both OVMF_CODE and writable OVMF_VARS files")
        command.extend([
            "-drive", f"if=pflash,format=raw,readonly=on,file={ovmf_code}",
            "-drive", f"if=pflash,format=raw,file={ovmf_vars}",
        ])

    command.extend([
        "-cdrom", str(iso_path),
        "-vga", "std",
        "-display", "none",
        "-serial", f"file:{serial_log}",
        "-monitor", f"unix:{monitor_socket},server=on,wait=off",
        "-nic", "none",
        "-no-reboot",
    ])
    return command


def find_ovmf_pair(search_roots: Sequence[str | Path] | None = None) -> tuple[Path, Path] | None:
    """Find a matching OVMF CODE/VARS pair; 4M images are preferred when available."""
    if search_roots is None:
        code_env = os.environ.get("QELTRION_OVMF_CODE")
        vars_env = os.environ.get("QELTRION_OVMF_VARS")
        if code_env or vars_env:
            if not code_env or not vars_env:
                return None
            code, variables = Path(code_env), Path(vars_env)
            return (code, variables) if code.is_file() and variables.is_file() else None
        roots = (
            Path("/usr/share/OVMF"),
            Path("/usr/share/ovmf"),
            Path("/usr/share/qemu"),
            Path("/usr/share/edk2/ovmf"),
        )
    else:
        roots = tuple(Path(item) for item in search_roots)

    pairs = (
        ("OVMF_CODE_4M.fd", "OVMF_VARS_4M.fd"),
        ("OVMF_CODE.fd", "OVMF_VARS.fd"),
        ("OVMF_CODE.secboot.fd", "OVMF_VARS.fd"),
    )
    for root in roots:
        for code_name, vars_name in pairs:
            code, variables = root / code_name, root / vars_name
            if code.is_file() and variables.is_file():
                return code, variables
    return None


def _read_monitor_prompt(connection: socket.socket, timeout: float) -> bytes:
    deadline = time.monotonic() + timeout
    data = bytearray()
    while time.monotonic() < deadline:
        try:
            chunk = connection.recv(4096)
        except socket.timeout:
            continue
        if not chunk:
            break
        data.extend(chunk)
        if b"(qemu)" in data:
            return bytes(data)
    raise TimeoutError("QEMU monitor prompt was not received.")


def _is_valid_ppm(path: Path) -> bool:
    try:
        if path.stat().st_size <= 16:
            return False
        with path.open("rb") as image_file:
            return image_file.read(2) in {b"P3", b"P6"}
    except OSError:
        return False


def send_monitor_command(
    monitor_socket: str | Path,
    command: str,
    timeout: float = 3.0,
) -> bool:
    """Send one single-line HMP command and confirm the monitor returns its prompt."""
    if not command or "\n" in command or "\r" in command:
        return False
    connection = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        connection.settimeout(timeout)
        connection.connect(str(monitor_socket))
        _read_monitor_prompt(connection, timeout)
        connection.sendall((command + "\n").encode("utf-8"))
        response = _read_monitor_prompt(connection, timeout)
        return b"(qemu)" in response and b"Error" not in response
    except (OSError, TimeoutError):
        return False
    finally:
        connection.close()


def capture_screendump(
    monitor_socket: str | Path,
    output_path: str | Path,
    timeout: float = 3.0,
) -> bool:
    """Request a PPM screenshot and validate the image, not QEMU's response wording."""
    monitor_socket = Path(monitor_socket)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    resolved = str(output_path.resolve())
    if '"' in resolved or "\n" in resolved:
        return False
    try:
        output_path.unlink(missing_ok=True)
    except OSError:
        return False

    connection = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        connection.settimeout(timeout)
        connection.connect(str(monitor_socket))
        _read_monitor_prompt(connection, timeout)
        connection.sendall(f'screendump "{resolved}"\n'.encode("utf-8"))
        _read_monitor_prompt(connection, timeout)
        return _is_valid_ppm(output_path)
    except (OSError, TimeoutError):
        return _is_valid_ppm(output_path)
    finally:
        connection.close()


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _terminate_process(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            process.kill()
        process.wait(timeout=5)


def run_qemu_case(
    mode: str,
    iso_path: Path,
    artifact_dir: Path,
    timeout_seconds: int,
    *,
    qemu_binary: str,
    ovmf_pair: tuple[Path, Path] | None = None,
    desktop: bool = False,
    desktop_settle_seconds: int = 25,
) -> BootResult:
    artifact_dir.mkdir(parents=True, exist_ok=True)
    serial_log = artifact_dir / f"{mode}-serial.log"
    qemu_log = artifact_dir / f"{mode}-qemu.log"
    command_file = artifact_dir / f"{mode}-command.txt"
    screenshots: list[str] = []

    if not qemu_binary:
        result = BootResult(
            mode, "INCONCLUSIVE", "qemu-system-x86_64 is not installed in this runner.",
            serial_log=str(serial_log), qemu_log=str(qemu_log),
        )
        serial_log.write_text(result.reason + "\n", encoding="utf-8")
        return result

    with tempfile.TemporaryDirectory(prefix="qx-") as temp_dir:
        monitor_socket = Path(temp_dir) / "monitor.sock"
        ovmf_vars_copy: Path | None = None
        ovmf_code: Path | None = None
        if mode == "uefi":
            if not ovmf_pair:
                result = BootResult(
                    mode, "INCONCLUSIVE", "OVMF CODE/VARS firmware pair is unavailable.",
                    serial_log=str(serial_log), qemu_log=str(qemu_log),
                )
                serial_log.write_text(result.reason + "\n", encoding="utf-8")
                return result
            ovmf_code, ovmf_vars_template = ovmf_pair
            ovmf_vars_copy = Path(temp_dir) / "OVMF_VARS.fd"
            shutil.copyfile(ovmf_vars_template, ovmf_vars_copy)

        command = build_qemu_command(
            mode,
            iso_path,
            serial_log,
            monitor_socket,
            ovmf_code=ovmf_code,
            ovmf_vars=ovmf_vars_copy,
            qemu_binary=qemu_binary,
        )
        command_file.write_text("\n".join(command) + "\n", encoding="utf-8")
        started = time.monotonic()
        try:
            with qemu_log.open("wb") as qemu_output:
                process = subprocess.Popen(
                    command,
                    stdout=qemu_output,
                    stderr=subprocess.STDOUT,
                    start_new_session=True,
                )
                try:
                    first_capture_at = min(8.0, max(0.5, timeout_seconds * 0.08))
                    bootloader_input_at = min(30.0, max(1.0, timeout_seconds * 0.20))
                    first_capture_done = False
                    bootloader_input_sent = False
                    while True:
                        elapsed = time.monotonic() - started
                        serial_text = _read_text(serial_log)
                        process_code = process.poll()
                        status, reason = classify_boot_result(
                            serial_text,
                            qemu_exit_code=process_code,
                            timed_out=False,
                        )

                        if elapsed >= first_capture_at and not first_capture_done:
                            screenshot = artifact_dir / f"{mode}-screen-at-boot.ppm"
                            if capture_screendump(monitor_socket, screenshot):
                                screenshots.append(str(screenshot))
                            first_capture_done = True

                        # Debian Live's default ISOLINUX timeout is zero. Confirm the
                        # firmware-loaded boot menu with a virtual keyboard Enter key.
                        # This still boots the ISO through firmware; no kernel shortcut.
                        if elapsed >= bootloader_input_at and not bootloader_input_sent:
                            screenshot = artifact_dir / f"{mode}-screen-before-boot-key.ppm"
                            if capture_screendump(monitor_socket, screenshot):
                                screenshots.append(str(screenshot))
                            key_sent = send_monitor_command(monitor_socket, "sendkey ret 100")
                            evidence = (
                                f"elapsed_seconds={elapsed:.2f}\n"
                                "command=sendkey ret 100\n"
                                f"monitor_command_accepted={str(key_sent).lower()}\n"
                                "purpose=confirm firmware-loaded Debian Live boot menu\n"
                            )
                            (artifact_dir / f"{mode}-bootloader-input.txt").write_text(
                                evidence, encoding="utf-8"
                            )
                            bootloader_input_sent = True

                        if status == "PASS":
                            screenshot = artifact_dir / f"{mode}-screen-at-login.ppm"
                            if capture_screendump(monitor_socket, screenshot):
                                screenshots.append(str(screenshot))

                            if desktop and desktop_settle_seconds > 0 and process.poll() is None:
                                settle_deadline = time.monotonic() + desktop_settle_seconds
                                while time.monotonic() < settle_deadline and process.poll() is None:
                                    time.sleep(min(1.0, max(0.0, settle_deadline - time.monotonic())))
                                desktop_shot = artifact_dir / f"{mode}-desktop-after-settle.ppm"
                                if capture_screendump(monitor_socket, desktop_shot):
                                    screenshots.append(str(desktop_shot))

                            return BootResult(
                                mode, "PASS", reason, time.monotonic() - started,
                                process.poll(), str(serial_log), str(qemu_log), tuple(screenshots),
                            )

                        if status == "FAIL":
                            screenshot = artifact_dir / f"{mode}-screen-at-failure.ppm"
                            if capture_screendump(monitor_socket, screenshot):
                                screenshots.append(str(screenshot))
                            return BootResult(
                                mode, "FAIL", reason, elapsed, process_code,
                                str(serial_log), str(qemu_log), tuple(screenshots),
                            )

                        if elapsed >= timeout_seconds:
                            screenshot = artifact_dir / f"{mode}-screen-at-timeout.ppm"
                            if capture_screendump(monitor_socket, screenshot):
                                screenshots.append(str(screenshot))
                            timed_status, timed_reason = classify_boot_result(
                                serial_text, qemu_exit_code=process.poll(), timed_out=True
                            )
                            return BootResult(
                                mode, timed_status, timed_reason, elapsed, process.poll(),
                                str(serial_log), str(qemu_log), tuple(screenshots),
                            )

                        time.sleep(min(1.0, max(0.05, timeout_seconds - elapsed)))
                finally:
                    _terminate_process(process)
        except OSError as error:
            qemu_log.write_text(f"Could not start QEMU: {error}\n", encoding="utf-8")
            serial_log.touch(exist_ok=True)
            return BootResult(
                mode, "INCONCLUSIVE", f"QEMU could not be started: {error}",
                time.monotonic() - started, None, str(serial_log), str(qemu_log), tuple(screenshots),
            )


def desktop_evidence_summary(serial_logs: Iterable[str], screenshots: Iterable[str | Path]) -> str:
    """Describe graphical evidence without treating service-start as visual success."""
    logs = "\n".join(serial_logs)
    lightdm_seen = bool(re.search(r"Started Light Display Manager|Started lightdm\.service", logs, re.IGNORECASE))
    existing_shots = [Path(item).name for item in screenshots if Path(item).is_file()]
    shot_text = ", ".join(existing_shots) if existing_shots else "No screenshot was captured."
    return (
        "DESKTOP_GRAPHICAL_STATUS=INCONCLUSIVE\n"
        f"SCREENSHOT_EVIDENCE={shot_text}\n"
        f"LIGHTDM_SERVICE_START_MARKER={'observed' if lightdm_seen else 'not observed'}\n"
        "A LightDM service-start marker is not proof that the greeter or Xfce session is visible.\n"
        "Review the saved QEMU screenshots before making any graphical-desktop validation claim.\n"
        "This automated check does not promote graphical evidence to PASS."
    )


def validation_exit_code(statuses: Sequence[str]) -> int:
    if any(status == "FAIL" for status in statuses):
        return 1
    if any(status != "PASS" for status in statuses):
        return 2
    return 0


def _write_result(artifact_dir: Path, result: BootResult) -> None:
    (artifact_dir / f"{result.mode}.status").write_text(result.status + "\n", encoding="utf-8")
    (artifact_dir / f"{result.mode}-result.json").write_text(
        json.dumps(asdict(result), indent=2) + "\n", encoding="utf-8"
    )


def run_validation(
    iso_path: Path,
    artifact_dir: Path,
    *,
    timeout_seconds: int,
    desktop: bool,
    desktop_settle_seconds: int,
    xorriso_binary: str,
    qemu_binary: str,
    ovmf_pair: tuple[Path, Path] | None,
) -> int:
    artifact_dir.mkdir(parents=True, exist_ok=True)
    if not iso_path.is_file() or iso_path.stat().st_size == 0:
        print(f"FAIL: ISO does not exist or is empty: {iso_path}", file=sys.stderr)
        (artifact_dir / "SUMMARY.txt").write_text("BIOS=FAIL\nUEFI=FAIL\nEXIT_CODE=1\n", encoding="utf-8")
        return 1

    report_path = artifact_dir / "eltorito-report.txt"
    bios_result: BootResult
    uefi_result: BootResult
    if not xorriso_binary:
        reason = "xorriso is unavailable; El Torito firmware entries could not be inspected."
        bios_result = BootResult("bios", "INCONCLUSIVE", reason)
        uefi_result = BootResult("uefi", "INCONCLUSIVE", reason)
    else:
        try:
            inspection = subprocess.run(
                [xorriso_binary, "-indev", str(iso_path), "-report_el_torito", "plain"],
                capture_output=True, text=True, timeout=30, check=False,
            )
            report = inspection.stdout + inspection.stderr
            report_path.write_text(report, encoding="utf-8")
            if inspection.returncode != 0:
                raise RuntimeError(f"xorriso exited with {inspection.returncode}")
            platforms = parse_eltorito_platforms(report)
            if not platforms["bios"]:
                bios_result = BootResult("bios", "FAIL", "ISO El Torito catalog has no BIOS boot entry.")
            else:
                bios_result = run_qemu_case(
                    "bios", iso_path, artifact_dir, timeout_seconds,
                    qemu_binary=qemu_binary, desktop=desktop,
                    desktop_settle_seconds=desktop_settle_seconds,
                )

            if not platforms["uefi"]:
                uefi_result = BootResult("uefi", "FAIL", "ISO El Torito catalog has no UEFI boot entry.")
            elif not ovmf_pair:
                uefi_result = BootResult("uefi", "INCONCLUSIVE", "OVMF CODE/VARS firmware pair is unavailable.")
                (artifact_dir / "uefi-serial.log").write_text(uefi_result.reason + "\n", encoding="utf-8")
            else:
                uefi_result = run_qemu_case(
                    "uefi", iso_path, artifact_dir, timeout_seconds,
                    qemu_binary=qemu_binary, ovmf_pair=ovmf_pair, desktop=desktop,
                    desktop_settle_seconds=desktop_settle_seconds,
                )
        except (OSError, subprocess.SubprocessError, RuntimeError) as error:
            reason = f"ISO firmware preflight could not be completed: {error}"
            bios_result = BootResult("bios", "INCONCLUSIVE", reason)
            uefi_result = BootResult("uefi", "INCONCLUSIVE", reason)

    _write_result(artifact_dir, bios_result)
    _write_result(artifact_dir, uefi_result)

    screenshots = list(bios_result.screenshots) + list(uefi_result.screenshots)
    if desktop:
        desktop_report = desktop_evidence_summary(
            (_read_text(Path(bios_result.serial_log)), _read_text(Path(uefi_result.serial_log))),
            screenshots,
        )
        (artifact_dir / "desktop-evidence.txt").write_text(desktop_report + "\n", encoding="utf-8")

    exit_code = validation_exit_code([bios_result.status, uefi_result.status])
    summary = [
        "QELTRION BOOT VALIDATION V1",
        f"ISO={iso_path}",
        f"BIOS={bios_result.status}: {bios_result.reason}",
        f"UEFI={uefi_result.status}: {uefi_result.reason}",
        f"BIOS_SERIAL_LOG={bios_result.serial_log or 'not created'}",
        f"UEFI_SERIAL_LOG={uefi_result.serial_log or 'not created'}",
        f"SCREENSHOTS={len(screenshots)}",
        f"DESKTOP_GRAPHICAL_STATUS={'INCONCLUSIVE' if desktop else 'NOT_REQUESTED'}",
        f"EXIT_CODE={exit_code}",
    ]
    (artifact_dir / "SUMMARY.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    for result in (bios_result, uefi_result):
        print(f"{result.mode.upper()}: {result.status} — {result.reason}")
    print(f"Evidence directory: {artifact_dir}")
    print(f"Exit code: {exit_code}")
    return exit_code


def positive_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Qeltrion ISO via BIOS and UEFI optical boot.")
    parser.add_argument("iso", type=Path, help="built Live ISO to boot through its optical image")
    parser.add_argument("artifact_dir", type=Path, help="directory for logs, status files, and QEMU PPM captures")
    parser.add_argument("--timeout-seconds", type=positive_int,
                        default=positive_int(os.environ.get("QELTRION_BOOT_TIMEOUT_SECONDS", "150")))
    parser.add_argument("--desktop", action="store_true",
                        help="also capture post-login desktop screenshots; graphical status remains INCONCLUSIVE")
    parser.add_argument("--desktop-settle-seconds", type=int,
                        default=int(os.environ.get("QELTRION_DESKTOP_SETTLE_SECONDS", "25")))
    parser.add_argument("--xorriso", default=os.environ.get("QELTRION_XORRISO_BINARY") or shutil.which("xorriso") or "")
    parser.add_argument("--qemu", default=os.environ.get("QELTRION_QEMU_BINARY") or shutil.which("qemu-system-x86_64") or "")
    parser.add_argument("--ovmf-code", default=os.environ.get("QELTRION_OVMF_CODE"))
    parser.add_argument("--ovmf-vars", default=os.environ.get("QELTRION_OVMF_VARS"))
    args = parser.parse_args(argv)

    if args.desktop_settle_seconds < 0:
        parser.error("--desktop-settle-seconds cannot be negative")

    pair = None
    if args.ovmf_code or args.ovmf_vars:
        if args.ovmf_code and args.ovmf_vars:
            code, variables = Path(args.ovmf_code), Path(args.ovmf_vars)
            if code.is_file() and variables.is_file():
                pair = (code, variables)
    else:
        pair = find_ovmf_pair()

    return run_validation(
        args.iso.resolve(),
        args.artifact_dir.resolve(),
        timeout_seconds=args.timeout_seconds,
        desktop=args.desktop,
        desktop_settle_seconds=args.desktop_settle_seconds,
        xorriso_binary=args.xorriso,
        qemu_binary=args.qemu,
        ovmf_pair=pair,
    )


if __name__ == "__main__":
    raise SystemExit(main())
