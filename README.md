# Qeltrion OS

**A Secure Computing Platform**

Qeltrion OS is a planned Debian-based Linux distribution focused on defensive cybersecurity, privacy-conscious computing, security education, and developer workflows.

> **Project status: Planning / pre-alpha.** This repository currently contains project documentation and an initial Live image build configuration. There is no bootable Qeltrion image or supported release yet.

## Project goals

- Build on mature upstream Linux and Debian components.
- Provide a maintainable environment for defensive security and authorized learning.
- Prefer secure defaults, reliable updates, clear documentation, and reproducible builds.
- Measure quality through tests and published evidence, not feature-count claims.

Qeltrion does not currently claim to be equivalent or superior to Kali Linux. The long-term goal is to develop a useful product with a clear, measurable reason to exist.

## First prototype target

The first prototype is based on **Debian 13 Trixie Stable**, targeting **amd64 (x86_64)** and a minimal Live image tested in QEMU. The base selection is documented in [ADR 0001](docs/decisions/0001-debian-base.md). The image has not yet been built or boot-tested.

The desktop environment, installer scope, and initial software collection remain subject to review.

## Documentation

- [Vision](docs/VISION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Debian base decision](docs/decisions/0001-debian-base.md)
- [First Live image build guide](build/live/README.md)
- [Security policy](SECURITY.md)

## Responsible use

Use security tools only on systems and networks you own or are explicitly authorized to assess. Qeltrion is experimental and must not be treated as a production security boundary.

## Contributing

Changes should be small, reviewable, documented, and tested. Do not commit credentials, private keys, or personal data. See the project documentation before proposing implementation work.
