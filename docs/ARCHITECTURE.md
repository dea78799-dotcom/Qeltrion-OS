# Qeltrion OS — Initial Architecture

**Status:** Debian base decision 0001 is accepted. Qeltrion 0.1 identity and command-line utilities are integrated into the Console image. The optional Xfce/X.Org/LightDM Desktop variant has passed hosted BIOS and UEFI guest-session validation; manual visual, input, recovery, and hardware checks remain open.

## 1. Architecture strategy

For the first versions, Qeltrion will be a Linux distribution assembled from upstream components rather than a new operating-system kernel.

Selected prototype foundation:

- **Base distribution:** Debian 13 Trixie Stable, as recorded in [ADR 0001](decisions/0001-debian-base.md).
- **Kernel:** Upstream Linux kernel supplied by Debian.
- **Userspace and packages:** Debian packages managed with APT.
- **Live image:** Debian Live tooling, using `live-build` from the Trixie archive.
- **Build and test environment:** Trixie build environment and QEMU virtual machines.
- **Primary target:** amd64 (x86_64) virtual machines first.

The build configuration should target the explicit codename `trixie`, not the moving `stable` alias. Re-evaluate the base before a public release and before the selected Debian support window ends.

## 2. System layers

### A. Base operating system
Boot process, Linux kernel, core userspace, system services, storage, networking, and package management supplied primarily by Debian.

### B. Qeltrion configuration
Project-owned defaults, system configuration, branding, documentation, and small integration packages. Changes should be isolated and reversible where practical.

The first identity layer sets `ID=qeltrion` and `ID_LIKE=debian`, identifies Debian 13 Trixie as the underlying base, and applies a Qeltrion hostname and console banner. The prototype release metadata is `0.1`; it is an experimental image label, not a claim of a stable release. A chroot hook replaces `/etc/os-release` while retaining Debian's upstream `/usr/lib/os-release` file.

### C. Defensive software collection
A curated set of tools for system inspection, network visibility, vulnerability management, incident response, privacy, and authorized security education.

Every included tool must have a documented source, license, maintenance status, purpose, and safe-use guidance. Inclusion is not an endorsement for use against systems without permission.

### D. User experience
The default Console image remains text-only. For the first graphical prototype, [ADR 0002](decisions/0002-desktop-environment.md) selects Xfce on X.Org with LightDM as a reversible baseline. Hosted QEMU has validated the X.Org/Xfce session and panel through BIOS and UEFI. This is not the finished Qeltrion desktop; greeter appearance, keyboard/mouse, resolution changes, TTY recovery, resource behavior on physical hardware, and hardware compatibility remain to be checked.

### E. Updates and integrity
Use upstream package signatures and repository metadata. Qeltrion-specific release artifacts should publish checksums and a component inventory. Any custom repository must have a documented signing and key-rotation process before public use.

### F. Quality engineering
Automated build checks, boot tests in QEMU, package checks, documentation checks, and release validation.

## 3. Initial repository layout

The repository should grow only as implementation needs arise. The proposed logical layout is:

```text
Qeltrion-OS/
├── docs/
│   └── decisions/ # Architecture Decision Records
├── build/         # Image build configuration and scripts
├── config/        # Qeltrion system defaults
├── packages/      # Project-owned package definitions
├── tests/         # Automated validation and smoke tests
└── README.md
```

Do not create empty directories solely to make the tree look complete.

## 4. Key design constraints

- Keep the base as close to upstream Debian as practical.
- Do not mix Testing or Unstable packages into the Trixie base.
- Evaluate individual official backports only when a concrete requirement justifies them.
- Avoid unnecessary kernel patches and long-lived forks.
- Do not run routine desktop applications as root.
- Do not silently weaken firewall, authentication, update, or privacy defaults.
- Keep secrets, signing keys, and personal data out of Git.
- Make build inputs and release outputs traceable.
- Clearly separate upstream components from Qeltrion-maintained code.

## 5. Decisions still open

| Decision | Current status | Evidence required |
|---|---|---|
| Debian base for first prototype | Debian 13 Trixie Stable; minimal Live image built and booted in QEMU | Reproducible build and boot evidence recorded |
| Qeltrion identity | 0.1 prototype metadata and chroot hook verified in the hosted Desktop/Console image build | SquashFS identity checks and QEMU boot evidence |
| Desktop environment | Xfce + X.Org + LightDM selected as an opt-in prototype; BIOS/UEFI guest session passes, human greeter and hardware checks remain | Graphical QEMU test, unprivileged session, input, resolution, resource use, accessibility, maintenance |
| Live image and installer scope | Minimal Live image first; installer TBD | Prototype and installation testing |
| Default tool collection | TBD | Threat model, user needs, license and maintenance review |
| Secure Boot support | TBD | Signing, key ownership, reproducible release process |
| Release/update channel | TBD | Repository design, signing, rollback and update tests |

## 6. Architecture change process

For significant changes, record the problem, alternatives, security implications, maintenance cost, test plan, and decision in a short Architecture Decision Record under `docs/decisions/`. Do not introduce a custom kernel, package manager, or update mechanism without a demonstrated requirement.

The current Qeltrion-owned command-line integration includes read-only Audit, Time, Battery, Applications, Control Center, System Information, Process Inventory, Resource Monitor, and systemd service-status utilities. These are diagnostic and inventory tools layered on Debian. They do not constitute a custom kernel, a separate userspace core, or a graphical desktop shell; the underlying OS core remains supplied by Debian.
