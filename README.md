# Qeltrion OS

**A Secure Computing Platform**

Qeltrion OS is a planned Debian-based Linux distribution focused on defensive cybersecurity, privacy-conscious computing, security education, and developer workflows.

> **Project status: Planning / pre-alpha.** This repository currently contains project documentation only. There is no bootable Qeltrion image or supported release yet.

## Project goals

- Build on mature upstream Linux and Debian components.
- Provide a maintainable environment for defensive security and authorized learning.
- Prefer secure defaults, reliable updates, clear documentation, and reproducible builds.
- Measure quality through tests and published evidence, not feature-count claims.

Qeltrion does not currently claim to be equivalent or superior to Kali Linux. The long-term goal is to develop a useful product with a clear, measurable reason to exist.

## First prototype target

The initial target is a minimal x86_64 Linux image that can be built reproducibly and booted in QEMU. The Debian release, desktop environment, installer scope, and initial software collection remain subject to review.

## Documentation

- [Vision](docs/VISION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Security policy](SECURITY.md)

## Responsible use

Use security tools only on systems and networks you own or are explicitly authorized to assess. Qeltrion is experimental and must not be treated as a production security boundary.

## Contributing

Changes should be small, reviewable, documented, and tested. Do not commit credentials, private keys, or personal data. See the project documentation before proposing implementation work.
