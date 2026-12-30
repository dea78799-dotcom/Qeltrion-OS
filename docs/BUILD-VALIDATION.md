# First Live Image Validation

## Current status (2026-12-29)

The historical sections below preserve earlier test snapshots. The latest Desktop evidence is run [52503949790](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52503949790): the Desktop ISO passed BIOS and UEFI optical boot, guest X.Org/Xfce session and panel checks, terminal launch, read-only service queries, and non-uniform session screenshot validation. The LightDM greeter still needs human visual review; keyboard/pointer interaction, resolution changes, TTY recovery, and physical hardware remain untested.

The Desktop validation profile is explicitly opt-in through the `workflow_dispatch` boolean input `desktop_validation` (default `false`). A normal manual Desktop build does not include temporary LightDM autologin or CI-only packages. Enable the input only when intentionally building the automated guest-validation image.


## Result

The first Debian Live image build completed successfully on 2026-12-27. The generated image booted in QEMU to a usable Debian text console with automatic live-user login.

The read-only audit utility was subsequently staged into a rebuilt Live image, that image was booted in QEMU, and the utility was executed inside the guest as root. The final report showed `SUMMARY: PASS`.

This validates the minimal Debian Live build path and the audit utility's image integration. It does **not** mean that Qeltrion-specific security features, a desktop environment, an installer, or a supported release are complete.

## Build environment

- Host: Windows 11 with WSL2
- Build distribution: Debian GNU/Linux 13 (Trixie), amd64
- live-build: 20250505+deb13u1
- debootstrap: 1.0.141
- QEMU: 10.0.13
- Target image: Debian 13 Trixie, amd64, ISO-hybrid

## Original image artifact

- Filename: `live-image-amd64.hybrid.iso`
- Observed size: 348 MB
- SHA-256: `c26e5f72203578649afe494525f631a86d1852bf844dcbb1b67118cfe1f82fef`

The ISO is a generated build artifact and is intentionally not committed to this source repository. The hash above belongs to the original baseline image, not the later audit-integrated image.

## Original boot smoke test

The baseline image was started in QEMU with 2 GiB RAM, 2 virtual CPUs, CD-ROM boot, and networking disabled (`-nic none`).

Observed results:

- Debian GNU/Linux 13 (Trixie) boot menu appeared.
- Linux kernel loaded: `6.12.122+deb13-amd64`.
- System reached `tty1` and automatically logged in as the live user.
- A shell prompt was available.
- `/etc/os-release` identified Debian GNU/Linux 13 (Trixie), `VERSION_ID=13`, `DEBIAN_VERSION_FULL=13.8`, and `IMAGE_ID=live`.
- `uname -a` reported x86_64 and the expected Debian kernel.
- `findmnt /` reported an `overlay` root filesystem mounted read-write.

## Read-only audit image integration

The audit-enabled image was built from the `feature/read-only-audit-tool-v1` worktree on 2026-12-27. The live-build log ended with `P: Build completed successfully`. The generated ISO was observed at approximately 348 MB.

In QEMU, the rebuilt image displayed the Debian 13 Live boot menu and reached the live-user shell. The included command `/usr/local/bin/qeltrion-audit` was executed inside the guest.

Observed audit behavior:

- The first unprivileged invocation reported that some inventory could be incomplete because it was not running as root.
- The privileged invocation detected the available `nft` tool and completed with `SUMMARY: PASS`.
- The report stated that no system configuration, packages, services, firewall rules, or network settings were changed.

The report's PASS status means the available inventory collectors completed without warnings. It is not a security assessment, vulnerability scan, or proof that the image is secure.

## First GitHub-hosted ISO build

The first hosted build completed successfully on 2026-12-28 using GitHub Actions run [52194664119](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52194664119), source commit `e477edb61d02204ab2aea86fc248a8ecf1cedf15`.

- Build container: `debian:trixie`
- `live-build`: `20250505+deb13u1`
- `debootstrap`: `1.0.141`
- Architecture: `amd64`
- ISO size: `364904448` bytes
- ISO SHA-256: `62ebcbb4fcb6bddcbdebe01165676a8959d615e6f180629439a34d9362c8418f`
- Artifact: `qeltrion-live-amd64-e477edb61d02204ab2aea86fc248a8ecf1cedf15` (GitHub artifact ID `18009761922`)

The artifact contained the ISO, `SHA256SUMS`, `BUILD-INFO.txt`, the package inventory, the build log, and `AUDIT-INTEGRATION.txt`. The SquashFS listing confirmed `/usr/local/bin/qeltrion-audit` was present with executable permissions. The downloaded artifact's checksum was independently verified against `SHA256SUMS` and matched.

This first hosted run occurred before the QEMU serial-boot step was added to the builder. The automated QEMU smoke test is tracked separately in the workflow's latest revision.

## Automated CI validation

The repository now contains `.github/workflows/ci.yml`. GitHub Actions ran the workflow on the audit feature branch for both push and pull-request events. Each run completed successfully with three matrix jobs:

- Python 3.11 — PASS
- Python 3.12 — PASS
- Python 3.13 — PASS
- `dash -n scripts/qeltrion-audit` — PASS in each job
- `dash -n build/live/auto/config` — PASS in each job

The automated CI workflow covers the fixture-based unit tests and shell syntax. A separate GitHub Actions workflow, `.github/workflows/build-live-image.yml`, builds the ISO in a Debian Trixie container, verifies the generated SquashFS, and uploads build evidence. Subsequent hosted Console and Desktop builds are recorded below. The hosted smoke harness currently uses direct kernel/initramfs boot rather than the ISO firmware/bootloader path.

## Limitations

- The default Console image is a text-console Debian Live prototype.
- The optional Xfce/X.Org/LightDM Desktop variant has passed hosted BIOS/UEFI guest-session checks in run [52503949790](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52503949790); greeter visual review, input, resolution, TTY recovery, and physical-hardware checks remain open.
- No Qeltrion-specific hardening profile, curated defensive tool collection, installer, or update workflow has been implemented or validated.
- The audit is a read-only inventory tool, not a complete security audit.
- A successful build, test suite, and QEMU smoke test do not establish production readiness.

## Reproduction

From `build/live` in the Debian WSL environment:

~~~sh
sh ./auto/config
sudo lb build
test -s live-image-amd64.hybrid.iso
sha256sum live-image-amd64.hybrid.iso
qemu-system-x86_64 -m 2048 -smp 2 -cdrom live-image-amd64.hybrid.iso -boot d -nic none
~~~


## Hosted QEMU boot validation

A later hosted build completed successfully in GitHub Actions run [52196474743](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52196474743), source commit `8ff95d9a884488900d9a97e376ed1a4e04110001`.

- Build container: `debian:trixie`; architecture: `amd64`.
- ISO size: `364904448` bytes.
- ISO SHA-256: `ad8f06d29cd31a8131ab77ca7aeb55233bba746b3dbb4745a87a4a5316d41bda`.
- Artifact ID: `18011531256`; includes `qemu-boot.log`.
- The artifact's ISO checksum was independently recomputed and matched `SHA256SUMS`.
- The QEMU serial log shows systemd reaching the login target and a `debian login:` prompt on `ttyS0`; the workflow completed successfully.

This is a direct-kernel/initramfs QEMU smoke test. It verifies the Live userspace reaches a serial login prompt, but bypasses firmware and the ISO bootloader menu. It is not a full BIOS/UEFI/GRUB validation. The separate workstation QEMU test previously verified the ISO boot menu and tty1 console.


## Qeltrion 0.1 Console ISO validation

The Qeltrion-branded Console variant completed its hosted build and headless QEMU smoke test in GitHub Actions run [52211960751](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52211960751), using source commit `d1873df3d80c67a381bd4b9330be904ecd07e604`.

- Build result: PASS; the Debian Trixie live-build process completed and produced the amd64 hybrid ISO.
- SquashFS integration: PASS; the workflow checked the presence of the Qeltrion Audit, Time, Battery, Applications, Control Center, System Information, Process Inventory, and Resource Monitor utilities.
- Script integrity: PASS; the workflow extracted and compared the integrated utility scripts against their source copies where configured, then checked POSIX shell syntax.
- Identity metadata: PASS; the workflow verified `ID=qeltrion`, `ID_LIKE=debian`, `VERSION_ID="0.1"`, `DEBIAN_CODENAME=trixie`, hostname `qeltrion`, and the Qeltrion prototype console banner.
- QEMU: PASS; the live kernel and initramfs reached the serial login/getty readiness marker.
- Uploaded artifact: [qeltrion-live-amd64-d1873df3d80c67a381bd4b9330be904ecd07e604-console](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52211960751/artifacts/18017410900). GitHub reports the uploaded archive digest as `1246041104905e108cdc5d5a92bf16232e1c79fda2362af72c1ffdf762e16f93`.

The successful QEMU check is a direct-kernel/initramfs serial-console smoke test. It does not validate firmware/bootloader menus, a graphical desktop, physical hardware, an installer, or update behavior.

## Optional graphical variant status

The Xfce/X.Org/LightDM package manifest and the manual `console` / `desktop` workflow input are present. Hosted Desktop run [52291956484](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52291956484) succeeded on 2026-12-28. Its SquashFS checks confirmed the Xfce, X.Org, LightDM, and GTK greeter packages, and the QEMU serial log contained the LightDM service-start marker after 60 seconds. The build artifact is [available here](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52291956484/artifacts/18049780737) (artifact ID `18049780737`). The run proves LightDM service startup in the smoke-test environment, not visible greeter output or a working Xfce user session.

Source CI [52294157537](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52294157537) passed 79 tests and POSIX shell syntax checks on Python 3.11, 3.12, and 3.13. The current Desktop smoke harness still boots an extracted kernel/initramfs directly with QEMU `-kernel` and `-initrd`; it bypasses firmware and the ISO bootloader menu. A graphical QEMU display capture, greeter inspection, unprivileged Xfce session verification, input checks, and a separate BIOS/UEFI boot test remain required. Do not call the Desktop variant visually validated until those checks pass.


## Qeltrion Boot Validation V1 — hosted evidence (2026-12-29)

The latest Desktop variant build and boot-validation workflow completed successfully in [GitHub Actions run 52436801726](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52436801726), using source commit `a13e2202d36f021208c7a41083b0e6f320f710b1` and the `desktop` workflow input.

- **Build and image integration:** PASS. Debian Trixie Live Build completed; the generated amd64 ISO and SquashFS were checked. The optional desktop package set (Xfce, X.Org, LightDM, and the GTK greeter) and Qeltrion identity/utilities were verified in the image.
- **Legacy BIOS:** PASS. QEMU booted the ISO as an optical disk through SeaBIOS and the guest reached the Live serial login/getty marker after 65 seconds.
- **UEFI:** PASS. QEMU booted the ISO as an optical disk through OVMF with a writable VARS copy; the guest reached the Live serial login/getty marker after 61 seconds.
- **Desktop session:** PASS. The separate Desktop validation boot used the BIOS path. The guest reported a responsive X.Org display, running LightDM, `xfce4-session`, and `xfce4-panel`; the validation terminal command launched successfully and the guest emitted `QELTRION_DESKTOP_VALIDATION_PASS`. The workflow reported that screenshots were saved.
- **Screenshot contract:** PASS for the required Xfce-session frame. The validator requires a valid, non-uniform PPM of at least 320×200 pixels. This is a structural/visual-content check, not human confirmation of the exact desktop appearance. The LightDM greeter frame remains diagnostic and must be reviewed manually before claiming that the greeter is visually verified.
- **Source CI:** PASS in [run 52436509753](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52436509753). All three matrix jobs (Python 3.11, 3.12, and 3.13) completed successfully, including the unit-test and POSIX shell syntax steps.

The uploaded Desktop artifact is [available from run 52436801726](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52436801726/artifacts/18110666626) (artifact ID `18110666626`, reported size 772,797,818 bytes). GitHub listed its artifact archive digest as `sha256:d2510833dcb5ae0cbf687796ebaf8168ca3d7fda1659771b0925d114d469a2b1`. This is the archive digest, not the ISO's `SHA256SUMS` value.

### Remaining validation

- Manually inspect the LightDM greeter screenshot; the current run does not prove that the greeter itself is visually correct.
- Add deterministic keyboard and pointer interaction checks.
- Validate resolution changes, TTY recovery, and a documented set of physical amd64 hardware profiles.
- Run the Desktop session path under UEFI as a separate test if UEFI graphical-session coverage is required.

The run proves the tested ISO build and the listed virtual-machine paths on the recorded source commit. It does not establish physical-hardware support, installer/update readiness, production security, or a complete Qeltrion operating system.


## Latest Desktop package-separation validation (2026-12-29)

The final-head source CI [run 52448629356](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52448629356) completed successfully on source commit `f3d0466c687dc9ccab7c33e916067729a4225eb5`. It passed 115 tests on each of Python 3.11, 3.12, and 3.13 (345 test executions total), plus the configured POSIX shell syntax checks.

The separate Desktop ISO build and guest-validation workflow [run 52503949790](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52503949790) completed successfully on the same source commit. The Debian Trixie build, artifact upload, and Desktop SquashFS package checks passed. The workflow verified the CI-only validation packages in the validation image, then ran the ISO through SeaBIOS and OVMF UEFI. Both firmware modes reached the guest serial login/getty marker and the X.Org/Xfce Desktop guest-validation marker. The guest checks cover LightDM, Xfce session and panel, terminal launch, read-only `qeltrion-services` checks, and a valid non-uniform Xfce-session screenshot.

The normal Desktop manifest contains the graphical baseline only; `x11-utils`, `procps`, and `xterm` are staged separately for CI validation. The existing `scripts/qeltrion-audit` was not changed in this package-separation work.

The uploaded GitHub artifact is [available from run 52503949790](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52503949790/artifacts/18137422904) (artifact ID `18137422904`). The reported SHA-256 `02eaa091afb6a6bd3431e17240de8a6d92a980be1361c01c27b2cd5d6cf0f356` is the artifact archive digest, not an independently verified ISO SHA-256.

### Remaining manual validation

- Visually inspect the LightDM greeter screenshot; the automated screenshot contract does not semantically identify the greeter.
- Test keyboard and pointer interaction.
- Test display resolution changes and TTY recovery.
- Test on physical amd64 hardware.

These checks are not established by the hosted QEMU guest tests. The successful build and CI runs do not establish production security, installer/update readiness, or a complete Qeltrion OS.
