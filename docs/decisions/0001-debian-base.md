# ADR 0001: Debian base for the first prototype

- **Status:** Accepted for the first prototype; subject to re-evaluation before a public release
- **Date:** 2026-12-27
- **Decision owners:** Qeltrion maintainers

## Context

Qeltrion needs a maintainable Linux foundation for its first x86_64 image. The initial choice is between Debian Stable and Debian Testing.

As of 2026-12-27:

- Debian 13 **Trixie** is the current Stable release; Debian 13.8 was released on 2026-11-21.
- Debian **Forky** is the current Testing release and has no published stable release date.
- Debian describes Stable as its production release and recommends it for general use. Testing provides newer packages, but packages have not yet been accepted into a stable release.
- Debian 13's stated lifecycle runs through full Debian support until 2028-08-09 and LTS until 2030-06-30. Architecture coverage is reduced during LTS, so Qeltrion must re-check amd64 support and package coverage before relying on that phase.
- The `live-build` package is available from the Trixie repository. Debian Live documents it as the framework for building customized Live images from a configuration directory.

## Decision

Use **Debian 13 Trixie Stable** as the base for Qeltrion's first prototype.

The first image target is **amd64 (x86_64)** and the first validation environment is **QEMU**. Build configuration should name the codename `trixie`, rather than the moving `stable` alias, so the intended base is explicit.

This decision is for the prototype foundation, not a promise that every future Qeltrion release will stay on Trixie. Re-evaluate the base before public release and well before the upstream support window ends.

## Alternatives considered

### Debian Stable — selected

Advantages:
- Production-oriented release recommended by Debian.
- More predictable package set and upgrade behavior.
- Defined maintenance lifecycle.
- `live-build` is available from the Trixie package archive.

Trade-offs:
- Some packages may be older than their Testing counterparts.
- Security fixes are generally backported rather than delivered by continuously replacing packages with new upstream feature versions.

### Debian Testing (Forky) — not selected

Advantages:
- Newer package versions and a more current development environment.

Trade-offs:
- It is a development distribution, not the production release Debian recommends for general use.
- Package transitions and regressions can increase maintenance and debugging work.
- No stable release date is currently published for Forky.

For a small project at the prototype stage, the additional maintenance burden is not justified by the need for newer packages.

## Package freshness policy

Start with the official Trixie repositories. Do not mix Testing or Unstable repositories into the base system.

When a specific application is too old for a documented product requirement, evaluate options in this order:

1. Use the supported Trixie package.
2. Evaluate one specific official backport, including its dependency and maintenance implications.
3. Consider another source only after a provenance, license, update, and rollback review.

Debian warns that backports are not tested as extensively as Stable and recommends selecting only individual packages that are actually needed. Qeltrion will not wholesale enable backports or replace the Stable base with Testing packages.

## Consequences

Positive:
- The project starts from a stable, documented upstream base.
- The first build can use Debian's packaged `live-build` tooling.
- The team can focus on image composition, defaults, validation, and user value instead of debugging a moving base distribution.

Costs and limitations:
- Newer security-related application versions may not always be present in Stable.
- The project must maintain an upgrade plan before the upstream support window ends.
- The decision is not fully validated until a Trixie image is built and boots in QEMU.

## Validation still required

This ADR records a research decision, not a successful system build.

- [ ] Build a minimal Trixie Live image using the packaged `live-build`.
- [ ] Boot the image in QEMU using an amd64 virtual machine.
- [ ] Record the build environment, package versions, commands, and image checksum.
- [ ] Confirm the image starts reliably and can reach a basic login or shell.
- [ ] Document any build or boot defects before expanding the image.

Until these checks pass, Qeltrion has **no validated bootable image**.

## Upstream references

References checked on 2026-12-27:

- [Debian Releases](https://www.debian.org/releases/) — current Stable and Testing tracks, release status, and lifecycle.
- [Debian 13 Trixie Release Information](https://www.debian.org/releases/trixie/) — Trixie support lifecycle and supported architectures.
- [Debian Backports](https://backports.debian.org/) — backport scope and caution about compatibility.
- [Debian Live Manual: Installation](https://live-team.pages.debian.net/live-manual/html/live-manual/installation.en.html) — build requirements and installation of `live-build`.
- [Debian Live Manual: Overview of tools](https://live-team.pages.debian.net/live-manual/html/live-manual/overview-of-tools.en.html) — `lb config`, `lb build`, and `lb clean`.
- [Trixie live-build package](https://packages.debian.org/trixie/live-build) — availability in the selected base.
