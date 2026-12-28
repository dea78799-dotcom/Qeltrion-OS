# Qeltrion Kernel — ARM64 Bring-up

This directory contains the first Qeltrion-owned kernel implementation. The current milestone is intentionally narrow: build a freestanding AArch64 ELF, enter at EL1 in QEMU, initialize a stack and BSS, initialize the PL011 UART, and print a deterministic boot marker.

## Build

Install an AArch64 cross compiler and binutils, then run from the repository root:

~~~sh
make arm64
~~~

Expected output:

~~~text
build/arm64/qeltrion-arm64.elf
build/arm64/qeltrion-arm64.map
~~~

Inspect the ELF:

~~~sh
make inspect
~~~

## Run in QEMU

Install `qemu-system-aarch64` and GNU coreutils (`timeout`), then run:

~~~sh
TIMEOUT_SECONDS=10 sh scripts/qemu-smoke.sh build/arm64/qeltrion-arm64.elf
~~~

The first smoke test passes only when the serial output contains the exact line `QELTRION_BOOT_OK`. QEMU is expected to remain running after boot, so the smoke script terminates it after the configured timeout.

The initial virtual profile is AArch64 QEMU `virt`, Cortex-A57, GICv3, 512 MiB RAM, and networking disabled. This validates only the virtual bring-up path; it is not evidence of physical-device compatibility.

## Current limitations

- EL1 entry only; unsupported exception levels halt.
- No exception vector table or interrupt handling yet.
- The device-tree pointer is received but not parsed.
- No memory allocator, MMU setup, scheduler, process model, IPC, drivers, or user space yet.
- This is a boot foundation, not a usable or secure operating system.
