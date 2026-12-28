# Qeltrion OS

**An Independent Microkernel Operating System**

Qeltrion OS is an independently developed operating system project. Its long-term design is based on a small custom microkernel, explicit memory and process isolation, capability-oriented access control, and modular system services.

> **Project status: Early development.** The architecture direction is documented, and a temporary Debian Live development environment has been built and booted in QEMU. A Qeltrion-owned ARM64 kernel ELF has not yet been produced. There is no supported release.

## Project goals

- Develop and maintain Qeltrion's own kernel and system interfaces.
- Build a modular operating system with clear boundaries between the microkernel, drivers, system services, and applications.
- Treat memory safety, isolation, least privilege, and testability as core engineering requirements.
- Provide a useful platform for operating-system learning, development, privacy-conscious computing, and defensive system work.
- Measure progress through tests, QEMU boot evidence, and documented limitations.

Qeltrion is not intended to be a Debian-based distribution as its final product. Debian is retained temporarily as a build, development, and inspection environment.

## First implementation target

The first kernel target is **AArch64 (ARM64) in QEMU's `virt` machine**. Initial work will focus on a cross-built kernel ELF and a serial-console boot marker. Real phones and other physical devices are out of scope until the virtual platform, memory model, exception handling, and scheduler have stable tests.

The initial implementation uses C11 for kernel subsystems and AArch64 assembly only for architecture-specific entry and context operations. Other CPU architectures and Rust integration can be evaluated later.

## Development environment and Audit

The existing Debian 13 Live build is a temporary development/test harness, not the Qeltrion kernel or final operating-system image.

The read-only `qeltrion-audit` workstream is retained. Its current Linux inventory and APT checks remain useful for inspecting the Debian development environment. As the microkernel gains stable diagnostic interfaces, Audit can gradually gain a Qeltrion-native read-only client. It will not be abandoned or placed in the privileged kernel merely to make it appear integrated.

## Documentation

- [Vision](docs/VISION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [ADR 0001: Debian development environment](docs/decisions/0001-debian-base.md)
- [ADR 0002: Custom microkernel direction](docs/decisions/0002-custom-microkernel.md)
- [Temporary Debian Live build guide](build/live/README.md)
- [Security policy](SECURITY.md)

## Responsible development

Early kernel work will be tested in QEMU and host-side test programs. Do not flash experimental kernel images or firmware to a primary phone. Qeltrion is experimental and must not be treated as a production security boundary.

## Contributing

Changes should be small, reviewable, documented, and tested. Do not commit credentials, private keys, or personal data. Kernel changes require relevant unit tests and QEMU evidence before a milestone is marked complete.
