# Qeltrion OS

**A Secure Computing Platform**

Qeltrion OS is an experimental Debian-based Linux distribution focused on defensive cybersecurity, privacy-conscious computing, security education, and developer workflows.

> **Project status: Experimental prototype.** The Debian 13 Trixie amd64 Console ISO has passed hosted QEMU optical-ISO boot validation through legacy BIOS and UEFI firmware. The opt-in Xfce/X.Org/LightDM Desktop ISO build and guest-session checks passed in both BIOS and UEFI modes in [run 52503949790](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52503949790), including X.Org, LightDM, the Xfce session and panel, terminal launch, read-only service checks, and required non-uniform Xfce-session screenshots. Source CI [run 52448629356](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52448629356) passed 115 tests on each of Python 3.11, 3.12, and 3.13, plus shell syntax checks. The LightDM greeter still needs human visual review; keyboard/pointer interaction, resolution changes, TTY recovery, and physical-hardware testing are not yet validated. This remains an experimental prototype, not a complete or supported release.

## Project goals

- Build on mature upstream Linux and Debian components.
- Provide a maintainable environment for defensive security and authorized learning.
- Prefer secure defaults, reliable updates, clear documentation, and reproducible builds.
- Measure quality through tests and published evidence, not feature-count claims.

Qeltrion does not currently claim to be equivalent or superior to Kali Linux. The long-term goal is to develop a useful product with a clear, measurable reason to exist.

## First prototype

The first prototype is based on **Debian 13 Trixie Stable**, targeting **amd64 (x86_64)**. The default Console ISO boots to a live-user text console. The read-only Audit and Qeltrion system utilities are staged into the Live filesystem; the Audit was previously run inside a rebuilt QEMU image as root and completed with `SUMMARY: PASS`. The optional Desktop variant adds Xfce, X.Org, and LightDM without changing the default Console package set.

GitHub Actions runs the fixture-based Python test suite on Python 3.11, 3.12, and 3.13, and checks the project shell scripts and Live-build configuration. The current hosted workflow also boots the generated ISO through SeaBIOS and OVMF firmware to the guest serial login/getty marker. The optional Desktop validation confirms the X.Org/Xfce session in both BIOS and UEFI modes, including the panel, LightDM process, terminal launch, read-only service checks, and valid non-uniform Xfce-session screenshots. It does not yet prove keyboard/pointer interaction, resolution changes, TTY recovery, physical-hardware compatibility, or that the LightDM greeter itself is visually correct.

The project does not yet have a visually verified desktop login/session, installer, complete Qeltrion-specific hardening profile, or curated defensive tool collection. The Audit report is an inventory, not a security assessment.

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
