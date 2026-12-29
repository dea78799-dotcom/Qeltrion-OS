# Qeltrion Boot Validation V1

`qeltrion-boot-validation` boots the ISO as an optical disk through QEMU firmware. It never supplies `-kernel` or `-initrd`. BIOS/UEFI modes send Return through the QEMU monitor to select the default Live entry; the selection and menu delay are recorded in `firmware-input.txt`. UEFI waits 20 seconds by default before sending Return so OVMF has time to load the GRUB menu; override this with `QELTRION_UEFI_BOOT_MENU_DELAY_SECONDS` when diagnosing slower firmware.

- `bios`: SeaBIOS/legacy PC firmware, optical boot order, and guest serial getty/login readiness.
- `uefi`: OVMF CODE and a fresh writable VARS copy, UEFI optical boot, and guest serial getty/login readiness.
- `desktop`: BIOS optical boot, LightDM-timed screenshot capture, and guest-side X.Org, Xfce session, panel, and xterm checks. The desktop validation profile is CI-only and auto-logs the `user` account into Xfce so the live session can be exercised.

Evidence is written to a mode-specific directory: the exact QEMU command, serial log, QEMU diagnostics, result record, OVMF variables (UEFI), a required Xfce-session PPM screenshot, and a best-effort LightDM greeter PPM screenshot. A required screenshot must be a valid, non-uniform 320x200-or-larger PPM; this prevents a blank frame from being counted as useful evidence, but does not semantically identify the greeter. A blank or unavailable greeter frame is recorded as diagnostic evidence and does not mask a functioning Xfce session. Review `desktop-greeter.ppm` visually before claiming that the LightDM greeter itself is visually verified. The LightDM service-start line is only a screenshot trigger and is never a desktop PASS condition. Desktop PASS still requires guest-side X.Org/Xfce/panel/terminal checks and a valid non-uniform screenshot of the actual Xfce session.

The desktop guest checks are gated behind `QELTRION_DESKTOP_VALIDATION=1` and are not staged in an ordinary desktop build. The CI validation image uses a 15-second LightDM auto-login delay, then verifies X.Org display connectivity, LightDM, `xfce4-session`, `xfce4-panel`, and a real `xterm` child process. It also invokes `qeltrion-services status`, `list`, and `failed` to prove that the read-only service monitor can query the systemd manager from the unprivileged desktop session. The monitor must not report a failed command; a valid `degraded` state is retained as a warning rather than treated as healthy. Keyboard/mouse input automation is not covered by V1.

Local usage (Debian Trixie):

```sh
sudo apt install qemu-system-x86 ovmf socat python3
QELTRION_BOOT_TIMEOUT_SECONDS=180 scripts/qeltrion-boot-validation bios path/to/live.iso artifacts/bios
QELTRION_BOOT_TIMEOUT_SECONDS=180 scripts/qeltrion-boot-validation uefi path/to/live.iso artifacts/uefi
```

For desktop, build the optional desktop variant with `QELTRION_DESKTOP_VARIANT=1 QELTRION_DESKTOP_VALIDATION=1` passed to `build/live/auto/config`, then run:

```sh
QELTRION_BOOT_TIMEOUT_SECONDS=240 scripts/qeltrion-boot-validation desktop path/to/desktop.iso artifacts/desktop
```

A PASS means the guest-side readiness checks reported success. It does not certify hardware compatibility, physical firmware behavior, or a complete desktop interaction test.
