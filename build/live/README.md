# First Qeltrion Live Image

This directory contains the experimental Debian Live build configuration.

## Prototype scope

- Debian 13 Trixie Stable
- amd64 (x86_64)
- ISO-hybrid Live image
- Debian archive area: `main`
- Minimal text-console system; no desktop environment, installer, or security-tool collection
- Boot smoke-tested in QEMU
- Read-only Qeltrion audit utility staged into the Live filesystem by `auto/config`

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

Record the build environment, package versions, command output, image size, and SHA-256 value in the issue or release evidence. See [the first build and boot validation record](../../docs/BUILD-VALIDATION.md) for the original prototype result.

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

After booting an ISO rebuilt from this branch, run the included audit:

~~~sh
/usr/local/bin/qeltrion-audit
~~~

## Current validation status

- [x] Build configuration shell syntax checked with `sh -n`.
- [x] Configuration argument forwarding tested with a stub `lb` command.
- [x] `lb config` executed with the actual Debian 13 `live-build` package.
- [x] Original minimal ISO build completed successfully.
- [x] Original ISO booted in QEMU to a usable live-user text console.
- [x] Build and boot evidence recorded in [BUILD-VALIDATION.md](../../docs/BUILD-VALIDATION.md).
- [x] Read-only audit utility and fixture tests added.
- [x] `auto/config` stages the audit into the next Live image; this behavior has fixture tests.
- [ ] Rebuild the ISO from this branch and run the audit inside the resulting QEMU Live session.

The original prototype passed its first build and boot smoke test. The new audit utility has not yet been run inside a rebuilt QEMU image. No security audit has been completed and this is not a supported production release.
