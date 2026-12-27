# Qeltrion OS — Initial Architecture

**Status:** Proposed; decisions marked “TBD” require validation.

## 1. Architecture strategy

For the first versions, Qeltrion will be a Linux distribution assembled from upstream components rather than a new operating-system kernel.

Proposed foundation:

- **Kernel:** Upstream Linux kernel supplied by the chosen Debian base.
- **Userspace and packages:** Debian packages managed with APT.
- **Live image:** Debian Live tooling, subject to a reproducible-build prototype.
- **Build and test environment:** Linux build host and QEMU virtual machines.
- **Primary target:** x86_64 virtual machines first.

The Debian release track (Stable or another supported track) must be selected after reviewing security maintenance, package availability, compatibility, and release cadence. Do not pin a release solely because it is the newest.

## 2. System layers

### A. Base operating system
Boot process, Linux kernel, core userspace, system services, storage, networking, and package management supplied primarily by upstream projects.

### B. Qeltrion configuration
Project-owned defaults, system configuration, branding, documentation, and small integration packages. Changes should be isolated and reversible where practical.

### C. Defensive software collection
A curated set of tools for system inspection, network visibility, vulnerability management, incident response, privacy, and authorized security education.

Every included tool must have a documented source, license, maintenance status, purpose, and safe-use guidance. Inclusion is not an endorsement for use against systems without permission.

### D. User experience
A desktop environment and carefully selected defaults. The desktop environment is **TBD** until memory use, accessibility, maintenance, and usability are compared.

### E. Updates and integrity
Use upstream package signatures and repository metadata. Qeltrion-specific release artifacts should publish checksums and a component inventory. Any custom repository must have a documented signing and key-rotation process before public use.

### F. Quality engineering
Automated build checks, boot tests in QEMU, package checks, documentation checks, and release validation.

## 3. Initial repository layout

The repository should grow only as implementation needs arise. The proposed logical layout is:

```text
Qeltrion-OS/
├── docs/          # Vision, architecture, roadmap, security policy
├── build/         # Image build configuration and scripts
├── config/        # Qeltrion system defaults
├── packages/      # Project-owned package definitions
├── tests/         # Automated validation and smoke tests
└── README.md
```

Do not create empty directories solely to make the tree look complete.

## 4. Key design constraints

- Keep the base as close to upstream Debian as practical.
- Avoid unnecessary kernel patches and long-lived forks.
- Do not run routine desktop applications as root.
- Do not silently weaken firewall, authentication, update, or privacy defaults.
- Keep secrets, signing keys, and personal data out of Git.
- Make build inputs and release outputs traceable.
- Clearly separate upstream components from Qeltrion-maintained code.

## 5. Decisions still open

| Decision | Current status | Evidence required |
|---|---|---|
| Debian release track | TBD | Support lifecycle, security updates, package availability |
| Desktop environment | TBD | Resource use, accessibility, usability, maintenance |
| Live image and installer scope | TBD | Prototype and installation testing |
| Default tool collection | TBD | Threat model, user needs, license and maintenance review |
| Secure boot support | TBD | Signing, key ownership, reproducible release process |
| Release/update channel | TBD | Repository design, signing, rollback and update tests |

## 6. Architecture change process

For significant changes, record the problem, alternatives, security implications, maintenance cost, test plan, and decision in a short Architecture Decision Record under `docs/decisions/`. Do not introduce a custom kernel, package manager, or update mechanism without a demonstrated requirement.
