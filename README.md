# Qeltrion OS

**A Secure Computing Platform**

Qeltrion OS is an experimental Debian-based Linux distribution focused on defensive cybersecurity, privacy-conscious computing, security education, and developer workflows.

> **Project status: Experimental prototype.** The minimal Debian Live ISO has been built and booted in QEMU. The read-only Qeltrion audit utility has also been integrated into a rebuilt image and executed successfully as root. Read-only `qeltrion-time`, `qeltrion-battery`, and `qeltrion-apps` utilities are being added for clock status, battery reporting, and installed desktop-application inventory; their inclusion in the next image is awaiting hosted build validation. This is not yet a complete or supported Qeltrion release.

## Project goals

- Build on mature upstream Linux and Debian components.
- Provide a maintainable environment for defensive security and authorized learning.
- Prefer secure defaults, reliable updates, clear documentation, and reproducible builds.
- Measure quality through tests and published evidence, not feature-count claims.

Qeltrion does not currently claim to be equivalent or superior to Kali Linux. The long-term goal is to develop a useful product with a clear, measurable reason to exist.

## First prototype

The first prototype is based on **Debian 13 Trixie Stable**, targeting **amd64 (x86_64)**. Its minimal ISO-hybrid image boots to a live-user text console. The read-only audit utility is staged into the Live filesystem and was run inside a rebuilt QEMU image; its root execution completed with `SUMMARY: PASS`. A separate draft feature adds the Qeltrion 0.1 OS identity, hostname, login banners, and branded ISO metadata; validation of the resulting image is still pending.

GitHub Actions runs the fixture-based Python test suite on Python 3.11, 3.12, and 3.13, and checks the project shell scripts and Live-build configuration. The GitHub-hosted Live ISO builder has completed its first build successfully. It created an amd64 ISO, verified the audit utility inside SquashFS, and uploaded the image with a SHA-256 checksum and build evidence. The identity branch extends that workflow to verify Qeltrion's OS metadata and console identity. A headless QEMU serial-boot check has now been added to the builder and is undergoing its first hosted validation.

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
