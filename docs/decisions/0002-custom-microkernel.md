# ADR 0002: Independent ARM64-first microkernel direction

- **Status:** Accepted for the Qeltrion product direction; implementation remains unstarted
- **Date:** 2026-12-28
- **Decision owners:** Qeltrion maintainers
- **Supersedes:** The Debian-distribution direction in the initial architecture proposal; ADR 0001 remains valid only for the temporary Debian development/test environment.

## Context

Qeltrion's intended outcome is an independently developed operating system with its own kernel and system architecture, not a Debian respin. A Debian Live image is useful as a reproducible build and inspection environment, but it does not satisfy the product goal by itself.

The uploaded SyntraOS Git bundle was reviewed as an architectural reference. Its documents describe a custom microkernel, platform-specific boot and CPU code, memory and process management, IPC, hardware drivers, system services, an application runtime, and a native UI. Its repository also demonstrates a modular CMake project, host-side unit tests, ARM64 cross-builds, and QEMU serial testing. Qeltrion starts with a small Makefile and standard-library Python tests; CMake/CTest can be evaluated when subsystem count warrants it. This is a reference for architecture and engineering workflow only.

The SyntraOS bundle's LICENSE states that its license terms are still under consideration. Qeltrion will not copy, vendor, or derive source code from that repository unless its reuse terms are clarified. Qeltrion will implement its own code and tests.

## Decision

Build Qeltrion as an **independent microkernel-based operating system**.

The first executable target will be **AArch64 (ARM64) under QEMU's `virt` machine**. The first milestone is a small kernel ELF that boots in QEMU and emits a deterministic serial-console readiness marker. Physical phones and other real devices are explicitly out of scope for the first bring-up.

The initial implementation language policy is:
- C11 for portable kernel and subsystem code.
- AArch64 assembly only where required for entry, exception vectors, context switching, and architecture-specific operations.
- Rust may be evaluated later; it is not a dependency for the first bootable milestone.

The architecture is divided into these layers:

1. **Boot and architecture layer:** entry point, linker layout, stack and BSS setup, exception vectors, UART, timer, interrupt controller, and device-tree discovery.
2. **Memory subsystem:** physical memory-region discovery, reservation, page allocator, address spaces, MMU configuration, and page-table management.
3. **Microkernel core:** scheduling, threads, process primitives, interrupt/exception dispatch, IPC, and capability checks.
4. **Driver and hardware abstraction layer:** explicit device interfaces; move drivers outside the privileged kernel where practical.
5. **System services:** process management, storage/filesystem, networking, logging, and other services as their interfaces become stable.
6. **User environment:** syscall boundary, native applications, runtime, shell, and eventually a graphical environment.

The kernel will remain deliberately small. Features will not be added to the privileged core merely for convenience; each kernel-resident feature needs a documented reason and test boundary.

## Role of the Debian Live prototype

The existing Debian 13 Trixie Live image and hosted builder will be retained temporarily as development, build, and inspection infrastructure. They are not the final Qeltrion operating system and will not be described as a Qeltrion microkernel release.

ADR 0001 remains useful for that temporary Debian environment and for the current Linux-based Audit tool. It no longer defines the final product kernel or operating-system architecture.

## Audit workstream — retained and gradual

The existing read-only `qeltrion-audit` tool will not be discarded.

Its current collectors inspect Linux system inventory and APT configuration, so they remain useful for the Debian development/test environment. APT-specific checks do not apply to the eventual freestanding microkernel.

Audit development will proceed alongside kernel work at a controlled pace:
1. Preserve the current read-only Linux inventory and APT checks, their redaction guarantees, and fixture tests.
2. Continue small, independently tested improvements without making Audit a blocker for kernel bring-up.
3. Once Qeltrion has stable kernel diagnostics and a user-space/service boundary, define read-only interfaces for memory, tasks, address spaces, capabilities, devices, and service state.
4. Add a Qeltrion-native audit client/service only after those interfaces exist and have permission checks.

Audit is a supporting security/diagnostic workstream, not a substitute for implementing the kernel and not a reason to put a large audit engine in privileged kernel code.

## Development and validation policy

- Develop one small subsystem per branch or reviewable change.
- Write host-side unit tests for parsers, allocators, state machines, and policy logic.
- Cross-compile the ARM64 kernel and inspect the resulting ELF and linker map.
- Run QEMU serial-boot tests before claiming a milestone passes.
- Add fault-injection and boundary tests for memory, scheduling, lifecycle, IPC, and capability changes.
- Do not run experimental firmware or kernel images on a primary phone; use QEMU until a separate device-support plan is reviewed.
- Do not claim security, stability, or hardware compatibility without reproducible evidence.

## Consequences

Positive:
- The project direction now matches an independently developed operating system rather than a customized Linux distribution.
- AArch64 QEMU provides a bounded, reproducible first target.
- The architecture can grow from boot and memory foundations into scheduling, IPC, services, and user space.
- Audit remains useful during the transition and can later evolve into a native diagnostic client.

Costs and limitations:
- A microkernel OS requires substantial work before it can run ordinary applications or offer a desktop.
- Debian packages, APT, and the existing Live image do not become kernel subsystems; they remain development infrastructure unless a later decision gives them another role.
- Real-device support, multiple CPU architectures, Android compatibility, networking, and a graphical shell are long-term work, not early milestones.
- The current Audit script cannot run directly on a freestanding kernel; a native client depends on future user-space interfaces.

## Initial acceptance criteria

- [ ] A documented ARM64 QEMU boot contract and toolchain.
- [ ] A minimal kernel ELF cross-builds reproducibly.
- [ ] QEMU starts the ELF and emits the Qeltrion boot marker on serial.
- [ ] Host-side tests and shell/build checks pass.
- [ ] The Debian Live environment and read-only Audit remain available during bring-up.
