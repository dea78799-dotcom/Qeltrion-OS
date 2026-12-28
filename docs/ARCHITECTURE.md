# Qeltrion OS — System Architecture

**Status:** Direction accepted; implementation is at the foundation stage. See [ADR 0002](decisions/0002-custom-microkernel.md).

## 1. Architecture strategy

Qeltrion is an **independent microkernel-based operating system**. The final system will use a Qeltrion-owned kernel and system interfaces rather than the Linux kernel and Debian userspace.

The first target is **AArch64 (ARM64) in QEMU**. A virtual machine is the first supported development platform; physical devices and additional CPU architectures remain out of scope until the core interfaces are stable.

Initial implementation policy:

- **Kernel language:** C11 for portable core and subsystem code.
- **Architecture code:** AArch64 assembly for entry, exception vectors, and context-switch operations where required.
- **Build:** a small Makefile-driven cross-build producing an ELF and linker map; host-side test helpers use Python's standard-library `unittest` initially.
- **Runtime validation:** QEMU serial-console boot tests.
- **Additional languages and architectures:** evaluate only after the first boot and test pipeline are repeatable.

The current Debian 13 Trixie Live image is retained as temporary development and inspection infrastructure. It is not the final Qeltrion operating system.

## 2. System layers

### A. Boot and architecture layer

Establish the kernel entry contract, linker layout, stack, BSS initialization, exception vectors, UART output, timer and interrupt-controller access, and device-tree discovery. Start with QEMU's virtual ARM64 platform. A standalone bootloader is not an early requirement; first prove the kernel entry path using QEMU's supported kernel loading.

### B. Memory subsystem

Discover physical memory regions and reserved areas, implement a physical page allocator, define kernel virtual-address layout, construct page tables, and enable the MMU only after mapping and rollback tests prove the required ranges.

### C. Microkernel core

Keep the privileged core deliberately small. Its responsibilities will include:

- Thread and process primitives.
- Scheduler and context switching.
- Exception and interrupt dispatch.
- Address-space isolation.
- Inter-process communication (IPC).
- Capability checks and controlled access to kernel objects.
- A small, documented system-call boundary when user mode is introduced.

### D. Drivers and hardware abstraction

Use explicit device interfaces and keep hardware-specific code behind architecture/platform boundaries. Move drivers outside the privileged kernel where practical. Driver isolation will depend on working address spaces, IPC, and capability enforcement; it will not be claimed before those mechanisms exist.

### E. System services

Add process management, device services, storage, filesystem, networking, logging, and other services incrementally. Each service needs a defined interface, ownership model, error behavior, and tests.

### F. User environment

After the kernel supports isolated user address spaces and system calls, introduce a native runtime and shell. A graphical environment is a later phase after input, display, memory, process, and service interfaces are reliable.

## 3. First virtual platform

The initial reference profile is QEMU's AArch64 `virt` machine with a Cortex-A57 CPU, GICv3, 512 MiB RAM, networking disabled, and serial output. The exact Qeltrion command line and readiness marker will be captured in the kernel bring-up guide and CI workflow before the first kernel milestone is declared complete.

QEMU validates a virtual platform only. It does not prove compatibility with a phone, a vendor boot chain, or physical hardware.

## 4. Quality and security engineering

- Test pure logic on the host before integrating it into privileged code.
- Use fixture tests for device-tree parsing, memory-region discovery, and state machines.
- Add boundary, rollback, and fault-injection tests for allocator, scheduler, lifecycle, and IPC changes.
- Cross-build and inspect the kernel ELF and linker map.
- Run QEMU serial-boot tests for boot-critical changes.
- Keep security claims tied to explicit test evidence.

## 5. Audit workstream

The existing read-only `qeltrion-audit` is preserved as a supporting workstream.

Today it inspects Linux inventory and APT configuration in the Debian development/test environment. These APT checks are specific to Debian and do not apply to the freestanding Qeltrion kernel. Audit will evolve gradually: preserve current collectors and redaction tests first, then add Qeltrion-native read-only diagnostics only after stable interfaces expose kernel memory, processes, capabilities, devices, and service state.

Audit is not a kernel subsystem and should not enlarge the privileged kernel.

## 6. Repository layout

Grow the source tree as implementation needs arise. The intended logical areas are:

```text
Qeltrion-OS/
├── kernel/
│   ├── arch/       # CPU and platform-specific code
│   ├── boot/       # entry, linker, and early boot
│   ├── core/       # microkernel core
│   ├── memory/     # physical and virtual memory
│   ├── scheduler/  # threads and scheduling
│   └── ipc/        # communication and capability interfaces
├── services/       # out-of-kernel system services
├── user/           # native runtime, shell, and applications
├── tools/          # build, test, and diagnostic utilities
├── tests/          # host-side and QEMU validation
├── Makefile       # initial freestanding kernel build
├── build/          # temporary development harness and build output
└── docs/
    └── decisions/  # Architecture Decision Records
```

This is a target organization, not a request to create empty directories. Add each area when its first implementation is ready.

## 7. Decisions and scope boundaries

| Decision | Status |
|---|---|
| Final product architecture | Custom microkernel; see ADR 0002 |
| First CPU target | AArch64 in QEMU |
| Kernel language | C11 plus limited AArch64 assembly for initial bring-up |
| Standalone bootloader | Deferred until a QEMU kernel-entry path is proven |
| x86_64 and RISC-V | Deferred until the architecture boundary is stable |
| Physical phone support | Deferred; no experimental flashing |
| Native shell and GUI | Later user-space milestones |
| Audit | Retained; gradual host-to-native diagnostic evolution |
| Debian Live ISO | Temporary development/inspection harness only |

For significant changes, record the problem, alternatives, security implications, maintenance cost, test plan, and decision in an ADR under `docs/decisions/`.
