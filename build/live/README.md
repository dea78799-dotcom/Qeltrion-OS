# First Qeltrion Live Image

This directory contains the experimental Debian Live build configuration.

## Prototype scope

- Debian 13 Trixie Stable
- amd64 (x86_64)
- ISO-hybrid Live image
- Debian archive area: `main`
- Minimal text-console system; no desktop environment, installer, or security-tool collection
- Booted to a live-user console in QEMU
- Read-only Qeltrion audit utility included in the rebuilt Live filesystem and executed successfully as root in QEMU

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

The configuration uses the Trixie-specific `lb_config(1)` option names: `--architecture`, `--binary-image`, and `--debian-installer none`. It also copies `scripts/qeltrion-audit` into `config/includes.chroot/usr/local/bin/` so the next ISO contains the audit utility. See the [Debian Trixie live-build manual page](https://manpages.debian.org/trixie/live-build/lb_config.1.en.html).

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

The workflow at `.github/workflows/ci.yml` runs automatically for pull requests and pushes to the main branch; it can also be started manually with `workflow_dispatch`. It runs the unit tests on Python 3.11, 3.12, and 3.13, and validates shell syntax with `dash -n`.

The source CI workflow does not build the ISO. A separate workflow, `.github/workflows/build-live-image.yml`, has been added for manual use. It builds inside a Debian Trixie container, checks that `qeltrion-audit` is present in the generated SquashFS filesystem, and uploads the ISO, SHA-256 checksum, package inventory, build log, and build metadata as an artifact with short retention. This workflow has not yet had its first hosted build. GitHub only exposes the manual Run workflow button after the workflow file exists on the repository's default branch; see [GitHub's manual workflow documentation](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow). The hosted builder does not currently boot the ISO in QEMU.

## Current validation status

- [x] Build configuration shell syntax checked with `dash -n`.
- [x] Configuration argument forwarding tested with a stub `lb` command.
- [x] `lb config` executed with the actual Debian 13 `live-build` package.
- [x] Original minimal ISO build completed successfully.
- [x] Original ISO booted in QEMU to a usable live-user text console.
- [x] Read-only audit utility and fixture tests added.
- [x] `auto/config` stages the audit into the Live filesystem.
- [x] All 8 unit tests passed locally on Python 3.13.5.
- [x] GitHub Actions matrix passed on Python 3.11, 3.12, and 3.13; both shell syntax checks passed.
- [x] Rebuilt ISO containing the audit utility booted in QEMU.
- [x] Audit utility executed inside the rebuilt Live image as root and reported `SUMMARY: PASS`.
- [x] First GitHub-hosted ISO artifact created; SHA-256 verification succeeded.
- [ ] Headless QEMU serial-getty smoke test passes on the latest builder revision.

The prototype is still experimental. No complete security assessment has been performed, and this is not a supported production release.
