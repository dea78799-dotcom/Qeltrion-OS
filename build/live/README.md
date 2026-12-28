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
- The optional Desktop package manifest is isolated from the default Console variant; hosted QEMU confirmed LightDM service startup, while greeter visibility and the Xfce session remain unverified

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

## Automated checks

The workflow at `.github/workflows/ci.yml` runs automatically for pull requests and pushes to the main branch; it can also be started manually with `workflow_dispatch`. It runs the unit tests on Python 3.11, 3.12, and 3.13, and validates all project shell scripts and the Live-build configuration with `dash -n`.

The source CI workflow does not build the ISO. A separate workflow, `.github/workflows/build-live-image.yml`, builds inside a Debian Trixie container, verifies the Qeltrion utilities and identity in SquashFS, then boots the kernel/initramfs in headless QEMU. The optional Desktop build additionally checks for Xfce, X.Org, and LightDM packages and waits for the LightDM service-start marker in the guest serial log. This marker proves service startup only; it does not prove that the greeter is visible or that an Xfce session works. The direct-kernel test bypasses BIOS/UEFI and the ISO bootloader menu. Latest source CI [52294157537](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52294157537) passed 79 tests on Python 3.11, 3.12, and 3.13. Hosted Desktop run [52291956484](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52291956484) verified the Xfce, X.Org, LightDM, and GTK greeter packages in SquashFS and observed the LightDM service-start marker after 60 seconds in QEMU. This proves service startup only: the greeter has not been visually inspected and an Xfce user session has not been verified. The smoke harness boots the kernel and initramfs extracted from the ISO, so it bypasses firmware and the ISO bootloader menu. The workflow now retains build/QEMU logs for upload after a failed build or smoke test; two regression tests cover that behavior.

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
- [x] Hosted Desktop build verified desktop packages and LightDM service startup in QEMU (run [52291956484](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52291956484)); greeter and Xfce session remain unverified.

The prototype is still experimental. No complete security assessment has been performed, and this is not a supported production release.

## Battery and application inventory utilities

The current feature branch stages two additional read-only commands into /usr/local/bin:

- qeltrion-battery status reads Linux power-supply data from /sys/class/power_supply. It reports battery charge/status when a battery is exposed by the hardware and reports whether an AC/USB power source is connected.
- qeltrion-apps list lists visible desktop application entries from /usr/share/applications. It filters non-application, hidden, and NoDisplay entries. It does not execute desktop entry commands.

The default Console image remains text-only. The optional Desktop variant includes a desktop stack, but it has not yet been visually verified. `qeltrion-battery` reports hardware battery and external-power data; `qeltrion-apps` inventories visible installed desktop application entries and does not launch them.
