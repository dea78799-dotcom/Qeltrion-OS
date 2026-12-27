# First Live Image Validation

## Result

The first Debian Live image build completed successfully on 2026-12-27. The generated image booted in QEMU to a usable Debian text console with automatic live-user login.

This validates the minimal Debian Live build path. It does **not** mean that Qeltrion-specific security features, a desktop environment, an installer, or a supported release are complete.

## Build environment

- Host: Windows 11 with WSL2
- Build distribution: Debian GNU/Linux 13 (Trixie), amd64
- live-build: 20250505+deb13u1
- debootstrap: 1.0.141
- QEMU: 10.0.13
- Target image: Debian 13 Trixie, amd64, ISO-hybrid

## Image artifact

- Filename: `live-image-amd64.hybrid.iso`
- Observed size: 348 MB
- SHA-256: `c26e5f72203578649afe494525f631a86d1852bf844dcbb1b67118cfe1f82fef`

The ISO is a generated build artifact and is intentionally not committed to this source repository.

## Boot smoke test

The image was started in QEMU with 2 GiB RAM, 2 virtual CPUs, CD-ROM boot, and networking disabled (`-nic none`).

Observed results:

- Debian GNU/Linux 13 (Trixie) boot menu appeared.
- Linux kernel loaded: `6.12.122+deb13-amd64`.
- System reached `tty1` and automatically logged in as the live user.
- A shell prompt was available.
- `/etc/os-release` identified Debian GNU/Linux 13 (Trixie), `VERSION_ID=13`, `DEBIAN_VERSION_FULL=13.8`, and `IMAGE_ID=live`.
- `uname -a` reported x86_64 and the expected Debian kernel.
- `findmnt /` reported an `overlay` root filesystem mounted read-write.

## Limitations

- The image is a minimal text-console Debian Live prototype.
- No desktop environment was configured or tested.
- No Qeltrion-specific branding, hardening profile, defensive tool collection, installer, or update workflow has been implemented or validated.
- A successful QEMU smoke test is not a security audit and does not establish production readiness.

## Reproduction

From `build/live` in the Debian WSL environment:

```sh
sh ./auto/config
sudo lb build
test -s live-image-amd64.hybrid.iso
sha256sum live-image-amd64.hybrid.iso
qemu-system-x86_64 -m 2048 -smp 2 -cdrom live-image-amd64.hybrid.iso -boot d -nic none
```
