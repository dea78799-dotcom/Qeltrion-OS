# Qeltrion OS

**A Secure Computing Platform**

Qeltrion OS is an experimental Debian-based Linux distribution focused on defensive cybersecurity, privacy-conscious computing, security education, and developer workflows.

> **Project status: Experimental prototype.** The first minimal Debian Live ISO has been built and booted to a usable text console in QEMU. This is a validated base image, not yet a complete or supported Qeltrion release.

## Project goals

- Build on mature upstream Linux and Debian components.
- Provide a maintainable environment for defensive security and authorized learning.
- Prefer secure defaults, reliable updates, clear documentation, and reproducible builds.
- Measure quality through tests and published evidence, not feature-count claims.

Qeltrion does not currently claim to be equivalent or superior to Kali Linux. The long-term goal is to develop a useful product with a clear, measurable reason to exist.

## First prototype

The first prototype is based on **Debian 13 Trixie Stable**, targeting **amd64 (x86_64)**. Its minimal ISO-hybrid image was built successfully and smoke-tested in QEMU, reaching a live-user text console. It currently has no desktop environment, installer, Qeltrion-specific hardening profile, or curated defensive tool collection.

The read-only system audit utility and fixture tests are implemented in the development branch. The Live build configuration now stages that utility into the next image; an actual QEMU test of the rebuilt image is still pending.

The base selection is documented in [ADR 0001](docs/decisions/0001-debian-base.md). The observed build and boot evidence is recorded in [First Live Image Validation](docs/BUILD-VALIDATION.md).

## Documentation

- [Vision](docs/VISION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Debian base decision](docs/decisions/0001-debian-base.md)
- [First Live image build guide](build/live/README.md)
- [Build and boot validation evidence](docs/BUILD-VALIDATION.md)
- [Security baseline design](docs/SECURITY-BASELINE.md)
- [Read-only system audit](scripts/README.md)
- [Security policy](SECURITY.md)

## Responsible use

Use security tools only on systems and networks you own or are explicitly authorized to assess. Qeltrion is experimental and must not be treated as a production security boundary.

## Contributing

Changes should be small, reviewable, documented, and tested. Do not commit credentials, private keys, or personal data. Generated build outputs such as ISO files, caches, and chroot trees are not source files and must not be committed. See the project documentation before proposing implementation work.
