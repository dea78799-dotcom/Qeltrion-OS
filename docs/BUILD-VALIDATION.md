# First Live Image Validation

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

The automated CI workflow covers the fixture-based unit tests and shell syntax. A separate manual workflow, `.github/workflows/build-live-image.yml`, has been added to build the ISO in a Debian Trixie container, check that the audit utility is present in the generated SquashFS filesystem, and upload the ISO with its checksum and build evidence. Its first hosted build has not yet been run. GitHub exposes its manual trigger after the workflow file is present on the repository's default branch. The hosted builder does not currently boot the ISO in QEMU; the QEMU integration above was verified separately on the project workstation.

## Limitations

- The default Console image is a text-console Debian Live prototype.
- An opt-in Xfce/X.Org/LightDM Desktop package variant is staged separately; hosted ISO and LightDM startup validation are in progress. A visible greeter and working Xfce session have not been confirmed.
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

The source commit used for this ISO predates the latest PR head only by documentation changes and a test-fixture cleanup. GitHub compare confirms that the six commits after the build source changed `docs/ROADMAP.md`, `scripts/README.md`, and `tests/test_build_config.py` only; no image-build source or workflow files changed.

The successful QEMU check is a direct-kernel/initramfs serial-console smoke test. It does not validate firmware/bootloader menus, a graphical desktop, physical hardware, an installer, or update behavior.

## Optional graphical variant status

The Xfce/X.Org/LightDM package manifest and the manual `console` / `desktop` workflow input are present. The first opt-in Desktop ISO build succeeded in hosted run [52214662275](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52214662275), and its artifact verified the desktop packages inside SquashFS. That earlier workflow run checked serial getty readiness, not LightDM startup. The updated manual workflow on `main` now includes a LightDM startup check and can check out `feature/qeltrion-identity-v1` as its source branch; this newer Desktop check still requires a manual workflow dispatch. Source CI [52217602980](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52217602980) passed all 76 tests and POSIX shell syntax checks on Python 3.11, 3.12, and 3.13. The earlier Console ISO build [52211960751](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52211960751) remains the last confirmed hosted Console artifact.

The current Desktop smoke test waits for a systemd serial-log marker indicating that LightDM started. This is stronger than checking package presence, but it is not proof that the greeter is visible or that an unprivileged Xfce session works. A graphical QEMU display capture, input checks, and session verification remain required. Do not call the Desktop variant visually validated until those checks pass.
