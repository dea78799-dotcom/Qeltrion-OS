# Qeltrion OS — Vision

**Working tagline:** An Independent Microkernel Operating System

**Project status:** Early development. The custom microkernel direction is documented; the first Qeltrion kernel ELF has not yet been produced.

## Mission

Qeltrion OS is an independently developed operating system built around a small custom microkernel. The project aims to provide a modular, testable platform with explicit boundaries between privileged kernel code, drivers, system services, and native applications.

Security, privacy, reliability, and understandable system behavior are design goals. They must be supported by implementation and test evidence rather than slogans.

## Intended users

- Students learning operating-system architecture and low-level programming.
- Developers interested in kernels, memory management, scheduling, IPC, and system services.
- System administrators and defenders who value transparent, testable system behavior.
- Future users of an independent computing platform, once a stable native user environment exists.

## Product principles

1. **Small privileged core:** Keep kernel-resident functionality limited to what requires privilege.
2. **Isolation by design:** Separate address spaces, IPC, capabilities, and least privilege are foundational.
3. **Modular architecture:** Define stable interfaces between kernel, drivers, services, and applications.
4. **Test-first engineering:** Exercise pure logic on the host and validate boot-critical behavior in QEMU.
5. **Transparency:** Publish source, build instructions, component provenance, limitations, and evidence.
6. **Evidence over claims:** Do not claim stability, security, performance, or hardware compatibility without reproducible tests.
7. **Incremental progress:** Complete and verify one subsystem before adding another.

## Initial product direction

The final product is a Qeltrion-owned microkernel OS, not a Debian-based Linux distribution. The first implementation target is AArch64 in QEMU. Physical devices, additional architectures, Android compatibility, networking, and a graphical environment are later decisions gated by core kernel progress.

A Debian 13 Live environment is retained temporarily to build, inspect, and test development artifacts. It is infrastructure for the project, not the final system kernel or userspace.

## Audit commitment

The existing read-only Audit tool remains part of the project. Initially it continues to inspect the Debian development/test environment and its APT configuration. As Qeltrion gains stable diagnostic interfaces, Audit can gradually gain a native read-only client. The Audit tool is not being abandoned, and it will not be inserted into privileged kernel code without a clear security and architecture need.

## Non-goals for the first kernel milestone

- A desktop or polished mobile interface.
- Physical phone installation or firmware flashing.
- Support for multiple CPU architectures simultaneously.
- Android application compatibility.
- A package manager, networking stack, or full filesystem before the kernel foundation exists.
- Claims of production security or general-purpose usability before the relevant subsystems are implemented and tested.

## How success will be measured

Early success means a reproducible ARM64 kernel ELF, a deterministic QEMU boot, tested memory and exception foundations, and a disciplined path to scheduling and isolation. Later success requires stable interfaces, native services and applications, documented hardware support, and sustained maintenance.

## Long-term ambition

Qeltrion may grow into a useful independent computing platform. This depends on sustained technical progress, careful security engineering, maintainable architecture, and evidence that the operating system works reliably. It is not a claim about the current prototype.
