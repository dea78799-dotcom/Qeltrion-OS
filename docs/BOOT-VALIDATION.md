# Qeltrion Boot Validation V1

This workflow validates the Live ISO through its firmware boot path. It supplements the existing direct-kernel diagnostic; it does not replace or relabel that test.

## Firmware paths

**BIOS** uses QEMU's PC machine and its default SeaBIOS firmware. The ISO is attached as a CD-ROM with `-cdrom` and selected with `-boot order=d`.

**UEFI** uses OVMF CODE firmware and a writable copy of the matching OVMF VARS template. The ISO is still attached as an optical image and booted through firmware.

Neither firmware test passes `-kernel` or `-initrd`. The script first inspects the El Torito catalog with xorriso and records the report.

The first real BIOS/UEFI artifact showed that Debian Live's default ISOLINUX menu waits indefinitely (`timeout 0`). The validator now captures the bootloader screen and sends an explicit virtual Enter key through the QEMU monitor after a short firmware settle period. This is ordinary keyboard input to the firmware-loaded boot menu; it does not bypass the bootloader. The input command and whether QEMU accepted it are recorded per firmware path.

## Serial readiness and safety

The validation build sets `QELTRION_BOOT_VALIDATION_SERIAL_CONSOLE=1`. This adds a serial console and verbose systemd status to that **validation ISO only**, so the guest can expose a deterministic serial login marker. The default `build/live/auto/config` behavior does not add the serial-console arguments.

The host attaches no writable guest disk and no network interface. The validator sends only the boot-menu Enter key; it does not inject shell commands. The serial logs, monitor input record, and QEMU monitor PPM screenshots are saved as artifacts. Screenshot success is determined from the actual PPM file header and size, not a fixed English response string from QEMU.

## Result semantics

- **PASS** — QEMU booted from the selected firmware path and the guest reached the Live serial login marker.
- **FAIL** — the required El Torito firmware entry is absent, a fatal boot marker appears, or QEMU exits before the readiness marker.
- **INCONCLUSIVE** — the timeout expires without a readiness marker, or a required validation tool/firmware is unavailable.

Process exit codes are deliberate: `0` means BIOS and UEFI both passed; `1` means at least one failed; `2` means at least one is inconclusive and none failed.

## Desktop screenshot evidence

When the workflow builds the Desktop variant, QEMU monitor `screendump` captures PPM images at boot/login and after a short settle interval. These images are uploaded with the build evidence.

The graphical status remains **INCONCLUSIVE** until the screenshots are visually reviewed. A LightDM service-start message is recorded only as a diagnostic; it is not evidence that the greeter is visible or that an Xfce session is usable. The automation never converts that service marker into a graphical PASS.

## Run locally

Install Python 3, xorriso, qemu-system-x86, and OVMF, then run:

```sh
python3 scripts/qeltrion-boot-validation.py path/to/live-image-amd64.hybrid.iso artifacts/boot-validation
```

For a Desktop image, add `--desktop`. Adjust the timeout with `QELTRION_BOOT_TIMEOUT_SECONDS` (default: 150 seconds) and the post-login screenshot delay with `QELTRION_DESKTOP_SETTLE_SECONDS` (default: 25 seconds).

The output directory contains the El Torito report, per-firmware serial and QEMU logs, command lines, boot-menu input records, machine-readable JSON results, status files, validated PPM screenshots where capture succeeds, and `SUMMARY.txt`.
