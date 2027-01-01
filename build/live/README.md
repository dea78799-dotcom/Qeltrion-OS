# First Qeltrion Live Image

This directory contains the experimental Debian Live build configuration.

## Prototype scope

- Debian 13 Trixie Stable
- amd64 (x86_64)
- ISO-hybrid Live image
- Debian archive area: `main`
- Default Console variant boots to a text console; optional Desktop variant stages Xfce, X.Org, and LightDM
- Booted to a live-user console in QEMU
- Read-only Qeltrion audit utility included in the rebuilt Live filesystem and executed successfully as root in QEMU
- Qeltrion 0.1 identity metadata and the read-only Audit, Time, Battery, Applications, Control Center, System Information, Process Inventory, and Resource Monitor utilities are staged by the current build configuration
- The optional Desktop package manifest is isolated from the default Console variant; hosted Desktop run [52503949790](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52503949790) validated X.Org/Xfce guest sessions through BIOS and UEFI. Human greeter review, keyboard/mouse interaction, display changes, TTY recovery, and physical hardware remain unverified

This is a build prototype, not a supported Qeltrion release.

## Build environment

Use a Debian 13 Trixie amd64 Linux environment with working root privileges, network access, and enough free disk space for package downloads and the build tree. A dedicated VM is preferable for repeatable builds. On WSL2, use the Linux filesystem (for example, under `~/`, not `/mnt/c`) and verify that the required mount and chroot operations are supported.

Install the build and test tools:

~~~sh
sudo apt update
sudo apt install live-build debootstrap qemu-system-x86
~~~

## Configure and build

From the repository root:

~~~sh
cd build/live
sh ./auto/config
sudo lb build
~~~

The configuration uses the Trixie-specific `lb_config(1)` option names: `--architecture`, `--binary-image`, and `--debian-installer none`. It copies `scripts/qeltrion-audit` into `config/includes.chroot/usr/local/bin/` and stages `scripts/qeltrion-identity` as a chroot hook. The hook assigns Qeltrion's prototype OS identity, hostname, and console banners; the build also sets the ISO application label and volume ID. The new identity branch is not considered image-validated until the hosted builder inspects the generated SquashFS. See the [Debian Trixie live-build manual page](https://manpages.debian.org/trixie/live-build/lb_config.1.en.html).

The expected output from an amd64 ISO-hybrid build is:

~~~text
live-image-amd64.hybrid.iso
~~~

Do not call this build successful until the file exists and is non-empty:

~~~sh
test -s live-image-amd64.hybrid.iso
sha256sum live-image-amd64.hybrid.iso
~~~

Record the build environment, package versions, command output, image size, and SHA-256 value in the issue or release evidence. See [the build and boot validation record](../../docs/BUILD-VALIDATION.md).

## Boot in QEMU

From `build/live`:

~~~sh
qemu-system-x86_64 \
  -m 2048 \
  -smp 2 \
  -cdrom live-image-amd64.hybrid.iso \
  -boot d \
  -nic none
~~~

The smoke test passes when the image boots to a usable console or a documented login prompt. Record the observed result; do not assume a login name or password.

Run the included audit from the Live session with administrative privileges so it can collect the full intended inventory:

~~~sh
sudo /usr/local/bin/qeltrion-audit
~~~

A successful `SUMMARY: PASS` means the available collectors completed without warnings. It is not a security score, penetration test, or certification.

## Live account and boot options

- The live user is `user` with the Debian Live default password `live`. The password is public knowledge, so it is not a security boundary.
- `sudo` asks for that password. The console still logs in automatically; the Desktop variant shows the LightDM greeter.
- Serial console and journal forwarding are off by default. Set `QELTRION_BOOT_VALIDATION_SERIAL_CONSOLE=1` before `auto/config` when running `qeltrion-boot-validation`; the hosted builder does this, so its ISO artifact includes those options.

## Desktop daily-use packages

The Desktop variant adds NetworkManager, Firefox ESR, PipeWire audio, Vietnamese locale and fonts, the IBus Unikey input method, and hardware firmware from Debian's `non-free-firmware` area (closed-source). It boots in Vietnamese (`vi_VN.UTF-8`) with a US keyboard layout; `Super+Space` switches to Unikey. The console variant uses `main` only. Wi-Fi and sound hardware cannot be exercised in QEMU and need a physical machine.

## Automated checks

The workflow at `.github/workflows/ci.yml` runs automatically for pull requests and pushes to the main branch; it can also be started manually with `workflow_dispatch`. It runs the unit tests on Python 3.11, 3.12, and 3.13, and validates all project shell scripts and the Live-build configuration with `dash -n`.

The source CI workflow does not build the ISO. A separate workflow, `.github/workflows/build-live-image.yml`, builds inside a Debian Trixie container, verifies the Qeltrion utilities and identity in SquashFS, then runs the Qeltrion Boot Validation V1 harness. BIOS mode boots the ISO optical medium through legacy PC firmware; UEFI mode boots the ISO through OVMF with a separate writable variable-store copy. Neither mode uses `-kernel` or `-initrd`. Both modes require a guest serial login/getty marker before recording PASS. The optional Desktop validation profile is explicitly opt-in through the workflow_dispatch boolean input `desktop_validation` (default `false`). When enabled for a Desktop build, it adds delayed LightDM autologin into Xfce, checks the active X.Org display, Xfce session, panel and an actual xterm launch, and captures QEMU monitor screenshots. Normal manual Desktop builds do not enable this profile or autologin. A LightDM service-start line schedules a best-effort greeter screenshot only and cannot satisfy desktop PASS. A missing or blank greeter image is diagnostic, while a non-uniform Xfce-session screenshot remains mandatory. The captured greeter still requires a human visual review, and keyboard/mouse interaction is not tested. The workflow saves the ISO, build metadata and checksum before boot validation and uploads available evidence with `if: always()`, including on test failure. See [Boot Validation V1](BOOT-VALIDATION-V1.md). Earlier hosted Desktop run [52291956484](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52291956484) and Run #74 [52295102031](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52295102031) used the former direct-kernel/service-marker smoke test and must not be treated as BIOS/UEFI or graphical desktop evidence.

## Current validation status

- [x] Build configuration shell syntax checked with `dash -n`.
- [x] Configuration argument forwarding tested with a stub `lb` command.
- [x] `lb config` executed with the actual Debian 13 `live-build` package.
- [x] Original minimal ISO build completed successfully.
- [x] Original ISO booted in QEMU to a usable live-user text console.
- [x] Read-only audit utility and fixture tests added.
- [x] Qeltrion 0.1 identity hook and ISO metadata staging added.
- [x] Read-only Time, Battery, Applications, Control Center, System Information, Process Inventory, and Resource Monitor utilities added with fixture tests and Live image staging.
- [x] `auto/config` stages the audit into the Live filesystem.
- [x] All 79 unit tests pass on Python 3.11, 3.12, and 3.13 in CI run [52294157537](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52294157537).
- [x] Rebuilt ISO containing the audit utility booted in QEMU.
- [x] Audit utility executed inside the rebuilt Live image as root and reported `SUMMARY: PASS`.
- [x] First GitHub-hosted ISO artifact created; SHA-256 verification succeeded.
- [x] Hosted headless QEMU smoke test reached the Live userspace serial login prompt (run 52196474743).
- [x] Boot Validation V1 implementation added on PR #10; local contract tests and PR CI pass on Python 3.11, 3.12 and 3.13.
- [x] Hosted Desktop BIOS and UEFI guest-session validation passed in run [52503949790](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52503949790); this supersedes earlier pending firmware-validation notes.
- [x] Desktop-variant run #100 built the graphical ISO and passed BIOS/UEFI boot; it exposed a greeter screenshot capture gate while LightDM autologin/Xfce session startup appeared in the guest serial log. The greeter capture is being changed to best-effort; a nonblank Xfce-session screenshot remains mandatory.
- [x] Hosted Desktop guest-session validation passed in BIOS and UEFI; [ ] human LightDM greeter review, keyboard/mouse, resolution, TTY recovery, and physical-hardware checks remain open.

The prototype is still experimental. No complete security assessment has been performed, and this is not a supported production release.

## Battery and application inventory utilities

The current feature branch stages two additional read-only commands into /usr/local/bin:

- qeltrion-battery status reads Linux power-supply data from /sys/class/power_supply. It reports battery charge/status when a battery is exposed by the hardware and reports whether an AC/USB power source is connected.
- qeltrion-apps list lists visible desktop application entries from /usr/share/applications. It filters non-application, hidden, and NoDisplay entries. It does not execute desktop entry commands.

The default Console image remains text-only. The optional Desktop variant includes Xfce, X.Org, and LightDM. Hosted QEMU guest-session checks pass; the LightDM greeter still needs human visual review. `qeltrion-battery` reports hardware battery and external-power data; `qeltrion-apps` inventories visible installed desktop application entries and does not launch them.
