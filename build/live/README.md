# Debian Live Development Environment

**Role:** Temporary build, inspection, and Audit environment. This is not the final Qeltrion operating system.

The project direction is now an independent ARM64-first microkernel OS. The Debian 13 Trixie Live image is retained during kernel bring-up because it provides a reproducible Linux environment for development tools, build inspection, and the current Linux-based read-only Audit utility.

## What this image is — and is not

- Debian 13 Trixie Stable, amd64 (x86_64).
- ISO-hybrid Live image used for development and test workflows.
- Boots to a text console in QEMU.
- May carry the read-only `qeltrion-audit` utility in the staged Audit branch.
- Does **not** contain or boot the Qeltrion microkernel.
- Is not a Qeltrion product release and does not represent the final OS architecture.

ADR 0001 records why Debian Trixie was selected for this temporary environment. [ADR 0002](../../docs/decisions/0002-custom-microkernel.md) defines the final microkernel direction.

## Build environment

Use a Debian 13 Trixie amd64 Linux environment with working root privileges, network access, and enough free disk space for package downloads and the build tree. A dedicated VM is preferable. On WSL2, use the Linux filesystem (for example, under `~/`, not `/mnt/c`) and verify that the required mount and chroot operations are supported.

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

The configuration uses the Trixie-specific `lb_config(1)` option names: `--architecture`, `--binary-image`, and `--debian-installer none`. See the [Debian Trixie live-build manual page](https://manpages.debian.org/trixie/live-build/lb_config.1.en.html).

The expected output from an amd64 ISO-hybrid build is:

~~~text
live-image-amd64.hybrid.iso
~~~

Do not call this development image build successful until the file exists and is non-empty:

~~~sh
test -s live-image-amd64.hybrid.iso
sha256sum live-image-amd64.hybrid.iso
~~~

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

This test validates the temporary Debian environment only. Qeltrion kernel boot validation will use a separate AArch64 ELF and QEMU serial-boot workflow.

## Audit

The existing `qeltrion-audit` remains useful for read-only inventory of this Linux environment. Its APT checks are specific to Debian. Keep its tests, redaction behavior, and non-mutating guarantees. Do not interpret a clean Linux Audit result as evidence that the future Qeltrion microkernel is secure.

## Current status

- [x] Debian 13 development image built and booted in QEMU in the staged prototype work.
- [x] A read-only Linux Audit utility has been integrated and run in the staged Audit workstream.
- [ ] Define and document the separate ARM64 Qeltrion kernel QEMU profile.
- [ ] Build and boot a Qeltrion-owned kernel ELF.
- [ ] Decide later whether this Debian Live harness remains useful after native build and diagnostic services exist.

The development environment is experimental and must not be presented as the Qeltrion microkernel.
