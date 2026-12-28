# Qeltrion OS — Roadmap

This roadmap describes evidence gates, not promised release dates. A phase is complete only when its acceptance criteria have evidence in the repository.

## Phase 0 — Project foundation and development harness

**Status:** Architecture direction documented; review and implementation remain in progress.

- [x] Create the public repository and project documentation.
- [x] Record the initial Debian Live development-environment decision (ADR 0001).
- [x] Decide that the final product is an independent microkernel OS (ADR 0002).
- [x] Establish the read-only Audit workstream and its non-destructive design.
- [ ] Review and approve the revised foundation documents.
- [ ] Document the ARM64 QEMU boot contract and cross-toolchain versions.

**Exit criteria:** Product architecture, temporary development environment, Audit role, and first kernel milestone are unambiguous.

## Phase 1 — ARM64 kernel bring-up

**Status:** Not started. The current Debian Live image is a development harness, not a Qeltrion kernel.

- [ ] Establish a reproducible AArch64 cross-compilation toolchain.
- [ ] Add a minimal linker script and kernel ELF target.
- [ ] Define the QEMU `virt` entry contract and safe initial CPU-state checks.
- [ ] Set up the initial stack and clear BSS.
- [ ] Initialize serial output and emit a deterministic Qeltrion boot marker.
- [ ] Add a QEMU serial-boot smoke test and retain its log as evidence.

**Exit criteria:** A Qeltrion-owned ARM64 kernel ELF builds reproducibly, boots in the documented QEMU profile, and reaches the serial readiness marker. No memory manager, user process, or desktop claim is made yet.

## Phase 2 — Platform discovery, exceptions, and memory foundation

- Parse the QEMU-provided device tree with bounds-checked tests.
- Discover usable RAM and reserved physical regions.
- Define the kernel image, stack, device, and reserved-memory boundaries.
- Implement a physical page allocator with allocation, free, exhaustion, and rollback tests.
- Implement exception vectors and a documented EL-level policy.
- Add timer and interrupt-controller discovery and tests.
- Design and validate page-table construction before enabling the MMU.

**Exit criteria:** Memory discovery and allocation are deterministic; required mappings are validated; exception and timer paths have QEMU evidence.

## Phase 3 — Kernel threads and scheduling

- Define thread state and ownership.
- Implement architecture context frames and context switching.
- Add a preemptive or cooperative scheduling policy only after the timer path is stable.
- Test scheduler transitions, stack ownership, termination, and safe resource reclamation.
- Add fault-injection and lifecycle boundary tests.

**Exit criteria:** Multiple kernel threads can switch in QEMU with deterministic trace evidence and no unverified resource reclamation.

## Phase 4 — Process isolation, IPC, and capabilities

- Define process identity and address-space ownership.
- Implement isolated address spaces and user-mode entry only after MMU permissions are verified.
- Define a narrow system-call ABI.
- Implement IPC with sender/receiver validation and bounded message resources.
- Add capability-based access to kernel objects and services.
- Test permission failures, invalid handles, lifecycle cleanup, and rollback.

**Exit criteria:** Separate execution contexts communicate only through documented, permission-checked interfaces.

## Phase 5 — Drivers and system services

- Introduce stable device and driver interfaces.
- Keep drivers outside the privileged kernel where practical.
- Add required console, timer, storage, and input services incrementally.
- Design a VFS/filesystem interface before adding persistent storage.
- Add networking only after device, memory, IPC, and service boundaries are testable.

**Exit criteria:** A small set of services can start, communicate, report failures, and recover through stable interfaces.

## Phase 6 — Native user environment

- Define the native executable format and loader.
- Add a minimal shell and basic system utilities.
- Build a small native application interface.
- Add input and display services when the lower layers are stable.
- Consider a desktop or mobile UI only after real end-to-end workflows can be tested.

**Exit criteria:** A user can boot Qeltrion in QEMU, reach a native shell, and run a small set of isolated native programs.

## Phase 7 — Additional architectures and hardware

- Review x86_64 support after architecture-specific code is isolated.
- Evaluate RISC-V only when there is a concrete test platform and maintenance capacity.
- Create a separate device-support plan before targeting physical phones or vendor boot chains.
- Do not flash experimental builds to a primary device.

**Exit criteria:** Each additional platform has its own boot, memory, interrupt, and device evidence.

## Continuous workstream — Read-only Audit

Audit remains active, but advances gradually alongside the kernel roadmap.

1. **Preserve:** keep the existing read-only Linux inventory tool, APT checks for the Debian development environment, secret redaction, and fixture tests.
2. **Harden:** make small, test-first improvements to existing collectors without changing system state.
3. **Specify:** define the data and permission contract for future Qeltrion diagnostics.
4. **Integrate later:** once stable kernel and service interfaces exist, add a read-only native diagnostic client for memory, process, capability, device, and service information.

The current Audit script is Linux-oriented; it is not expected to run inside the freestanding microkernel. A native implementation will be designed when the required user-space interfaces exist. Audit work must not block the first kernel boot milestone.

## Priority rule

Bootability, memory correctness, isolation, testability, and maintainability take priority over a large tool collection or a graphical interface. Security and compatibility claims require reproducible evidence.
