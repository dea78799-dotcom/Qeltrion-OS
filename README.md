# Qeltrion OS

**A Secure Computing Platform**

Qeltrion OS is an experimental Debian-based Linux distribution focused on defensive cybersecurity, privacy-conscious computing, security education, and developer workflows.

> **Project status: Experimental prototype.** The Debian 13 Trixie amd64 Console Live ISO has been built. The optional Xfce/X.Org/LightDM Desktop image was built and its desktop packages were verified in GitHub Actions [run #74](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52295102031) on 2026-12-28. That run's existing direct-kernel diagnostic reached the LightDM service-start marker; it did **not** validate BIOS/UEFI optical boot, a visible greeter, or a working Xfce session. Run #78 exposed an interactive boot-menu wait: the ISO contains BIOS and UEFI El Torito entries, but the firmware-launched Debian Live menu waits for keyboard input. The validator now records this behavior and sends an explicit boot-menu Enter key before waiting for the serial login marker; a new firmware-validation run is required to confirm the fix. This is not a complete or supported Qeltrion release.

## Project goals

- Build on mature upstream Linux and Debian components.
- Provide a maintainable environment for defensive security and authorized learning.
- Prefer secure defaults, reliable updates, clear documentation, and reproducible builds.
- Measure quality through tests and published evidence, not feature-count claims.

Qeltrion does not currently claim to be equivalent or superior to Kali Linux. The long-term goal is to develop a useful product with a clear, measurable reason to exist.

## First prototype

The first prototype is based on **Debian 13 Trixie Stable**, targeting **amd64 (x86_64)**. The default Console ISO boots to a live-user text console. The read-only Audit and Qeltrion system utilities are staged into the Live filesystem; the Audit was previously run inside a rebuilt QEMU image as root and completed with `SUMMARY: PASS`. The optional Desktop variant adds Xfce, X.Org, and LightDM without changing the default Console package set.

GitHub Actions runs the fixture-based Python test suite on Python 3.11, 3.12, and 3.13, and checks the project shell scripts and Live-build configuration. The branded Console ISO has passed hosted SquashFS checks and a headless QEMU serial-login smoke test. The optional Desktop build adds package-presence checks and a LightDM service-start marker check in QEMU; its current hosted run is tracked in the status link above. A visible greeter and working Xfce session still require graphical verification.

The project does not yet have a visually verified desktop login/session, installer, complete Qeltrion-specific hardening profile, or curated defensive tool collection. The Audit report is an inventory, not a security assessment.

The base selection is documented in [ADR 0001](docs/decisions/0001-debian-base.md). Build and runtime evidence is recorded in [First Live Image Validation](docs/BUILD-VALIDATION.md).

## Documentation

- [Vision](docs/VISION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Debian base decision](docs/decisions/0001-debian-base.md)
- [First Live image build guide](build/live/README.md)
- [Build and boot validation evidence](docs/BUILD-VALIDATION.md)
- [BIOS/UEFI boot validation V1](docs/BOOT-VALIDATION.md)
- [Security baseline design](docs/SECURITY-BASELINE.md)
- [Read-only system audit](scripts/README.md)
- [Security policy](SECURITY.md)

## Responsible use

Use security tools only on systems and networks you own or are explicitly authorized to assess. Qeltrion is experimental and must not be treated as a production security boundary.

## Contributing

Changes should be small, reviewable, documented, and tested. Do not commit credentials, private keys, or personal data. Generated build outputs such as ISO files, caches, and chroot trees are not source files and must not be committed. See the project documentation before proposing implementation work.
