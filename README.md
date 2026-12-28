# Qeltrion OS

**A Secure Computing Platform**

Qeltrion OS is an experimental Debian-based Linux distribution focused on defensive cybersecurity, privacy-conscious computing, security education, and developer workflows.

> **Project status: Experimental prototype.** The minimal Debian Live ISO has been built and booted in QEMU. The read-only Qeltrion audit utility has also been integrated into a rebuilt image and executed successfully as root. This is not yet a complete or supported Qeltrion release.

## Project goals

- Build on mature upstream Linux and Debian components.
- Provide a maintainable environment for defensive security and authorized learning.
- Prefer secure defaults, reliable updates, clear documentation, and reproducible builds.
- Measure quality through tests and published evidence, not feature-count claims.

Qeltrion does not currently claim to be equivalent or superior to Kali Linux. The long-term goal is to develop a useful product with a clear, measurable reason to exist.

## First prototype

The first prototype is based on **Debian 13 Trixie Stable**, targeting **amd64 (x86_64)**. Its minimal ISO-hybrid image boots to a live-user text console. The read-only audit utility is staged into the Live filesystem and was run inside a rebuilt QEMU image; its root execution completed with `SUMMARY: PASS`.

GitHub Actions runs the fixture-based Python test suite on Python 3.11, 3.12, and 3.13, and checks both POSIX shell scripts. A separate manual Live ISO builder has been added to the development branch; its first hosted build is still pending. The builder is designed to create the ISO, verify that the audit utility is inside the SquashFS filesystem, and upload the image with checksum and build evidence. QEMU boot validation remains a separate image-level test.

The image currently has no desktop environment, installer, Qeltrion-specific hardening profile, or curated defensive tool collection. The audit report is an inventory, not a security assessment.

The base selection is documented in [ADR 0001](docs/decisions/0001-debian-base.md). Build and runtime evidence is recorded in [First Live Image Validation](docs/BUILD-VALIDATION.md).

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
