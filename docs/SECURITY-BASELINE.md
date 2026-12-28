# Qeltrion Security Baseline v0.1 (Design)

**Status:** Proposed design; not implemented or security-tested.

This document defines minimum security properties for future Qeltrion image changes. It is a review checklist, not a claim that the current Debian Live prototype is hardened.

## 1. Scope and assumptions

Initial target: Debian 13 Trixie amd64 Live image, exercised in QEMU for development and defensive-security education. The prototype is not a trusted security boundary. It has no custom hardening profile, desktop, installer, update channel, or supported release.

## 2. Security objectives

1. Preserve Debian package authenticity and use supported Debian repositories.
2. Minimize installed software and enabled services.
3. Keep routine work unprivileged; require explicit elevation for administrative changes.
4. Make network exposure deliberate and documented.
5. Avoid collecting or transmitting user data by default.
6. Make image contents, build inputs, and release checksums inspectable.
7. Document an update path before describing an image as suitable for ongoing use.

## 3. Baseline requirements

| Area | Required default | Verification evidence |
|---|---|---|
| Package sources | Official Debian Trixie repositories unless an ADR approves an exception | Inspect APT source files and package origin |
| Package integrity | Keep APT repository signature verification enabled; no insecure-repository overrides | Inspect APT configuration and run package metadata update |
| Software scope | Install only packages required by documented user stories | Review tracked package lists and generated package inventory |
| Privilege | Interactive account is unprivileged; administrative changes require explicit elevation | Inspect account groups, sudo policy, and effective privileges |
| Services | No network-facing service enabled without a documented need | Enumerate enabled services and listening sockets |
| Firewall | Do not claim inbound protection until a policy is selected, enabled, and tested | Verify policy and expected inbound behavior in an isolated VM |
| Updates | Document security-update workflow; do not invent a custom updater | Inspect repositories and test normal APT update/upgrade |
| Privacy | No project telemetry, analytics, or background reporting by default | Inspect packages, enabled services, and network behavior |
| Release integrity | Publish SHA-256 checksums and package inventory for each test release | Recompute checksum and compare inventory to build output |

## 4. Live-image considerations

A Live image commonly uses a read-only compressed filesystem with a writable overlay. Changes in the overlay may not persist across reboot unless persistence is explicitly configured. The current prototype uses an overlay root; its writable mount does not imply persistent storage or encryption.

## 5. Change-control rules

- Every security-relevant default needs a rationale and verification method.
- Prefer Debian-supported mechanisms over custom patches.
- Do not disable security controls merely to make a build pass.
- Do not add third-party repositories or download-and-run scripts without documented provenance, integrity strategy, license review, and maintenance plan.
- Keep credentials, signing keys, personal data, and private vulnerability details out of Git.
- A failed security check blocks release claims until fixed or documented as a limitation.

## 6. Initial implementation order

1. Capture package and service inventories from the current image.
2. Confirm the Live user privilege model and document it.
3. Review APT sources and signature-verification settings.
4. Select and test a minimal firewall policy only after defining network use cases.
5. Add automated checks for the requirements above.
6. Repeat the QEMU boot smoke test after every image-affecting change.

## 7. Current status

The read-only inventory utility, eight fixture-based tests, and Live-build staging integration have been added to the development branch. The utility was run inside the rebuilt QEMU Live image. Its first unprivileged run warned that inventory could be incomplete; running it with administrative privileges completed with `SUMMARY: PASS` and detected the available `nft` inspection command. This result confirms collector completion only. It does not prove that an effective firewall policy is configured or that inbound traffic is filtered. The remaining requirements in this document are design requirements and have not been implemented or fully verified. A complete inventory snapshot has not yet been archived. See [first image validation](BUILD-VALIDATION.md).
