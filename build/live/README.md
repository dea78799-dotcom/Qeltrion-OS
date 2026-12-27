# First Qeltrion Live Image

This directory contains the initial, experimental Debian Live build configuration.

## Prototype scope

- Debian 13 Trixie Stable
- amd64 (x86_64)
- ISO-hybrid Live image
- Debian archive area: `main`
- Minimal text-console system; no desktop environment, installer, or security-tool collection
- Boot smoke-tested in QEMU

This is a build prototype, not a supported Qeltrion release.

## Build environment

Use a Debian 13 Trixie amd64 Linux environment with working root privileges, network access, and enough free disk space for package downloads and the build tree. A dedicated VM is preferable for repeatable builds. On WSL2, use the Linux filesystem (for example, under `~/`, not `/mnt/c`) and verify that the required mount and chroot operations are supported.

Install the build and test tools:

```sh
sudo apt update
sudo apt install live-build debootstrap qemu-system-x86
```

## Configure and build

From the repository root:

```sh
cd build/live
sh ./auto/config
sudo lb build
```

The configuration uses the Trixie-specific `lb_config(1)` option names: `--architecture`, `--binary-image`, and `--debian-installer none`. See the [Debian Trixie live-build manual page](https://manpages.debian.org/trixie/live-build/lb_config.1.en.html).

The expected output from an amd64 ISO-hybrid build is:

```text
live-image-amd64.hybrid.iso
```

Do not call this build successful until the file exists and is non-empty:

```sh
test -s live-image-amd64.hybrid.iso
sha256sum live-image-amd64.hybrid.iso
```

Record the build environment, package versions, command output, image size, and SHA-256 value in the issue or release evidence. See [the first build and boot validation record](../../docs/BUILD-VALIDATION.md) for the observed prototype result.

## Boot in QEMU

From `build/live`:

```sh
qemu-system-x86_64 \
  -m 2048 \
  -smp 2 \
  -cdrom live-image-amd64.hybrid.iso \
  -boot d \
  -nic none
```

The smoke test passes when the image boots to a usable console or a documented login prompt. Record the observed result; do not assume a login name or password.

## Current validation status

- [x] Build configuration shell syntax checked with `sh -n`.
- [x] Configuration argument forwarding tested with a stub `lb` command.
- [x] `lb config` executed with the actual Debian 13 `live-build` package.
- [x] ISO build completed successfully.
- [x] ISO booted in QEMU to a usable live-user text console.
- [x] Boot and checksum evidence recorded in [BUILD-VALIDATION.md](../../docs/BUILD-VALIDATION.md).

The prototype has passed its first build and boot smoke test. It has not undergone a security audit and is not a supported production release.
