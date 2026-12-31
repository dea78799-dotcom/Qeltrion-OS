# Qeltrion Security Baseline v0.1 (Design)

**Status:** Design with partial read-only verification implemented. This is not a security-tested configuration baseline or a hardening profile.

This document defines minimum security properties for future Qeltrion image changes. It is a review checklist, not a claim that the current Debian Live prototype is hardened.

## 1. Scope and assumptions

Initial target: Debian 13 Trixie amd64 Live image, exercised in QEMU for development and defensive-security education. The prototype is not a trusted security boundary. It has no custom hardening profile, installer, update channel, or supported release; an optional Xfce Desktop variant is under manual validation.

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
| Package integrity | Keep APT repository signature verification enabled; no insecure-repository overrides | Read-only inspection of effective APT configuration and per-source options; separately verify key trust, repository origin, and package provenance |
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
3. Inspect APT sources and signature-verification settings with the read-only audit; separately verify repository origin, keyring trust, and package provenance.
4. Select and test a minimal firewall policy only after defining network use cases.
5. Add automated checks for the requirements above.
6. Repeat the QEMU boot smoke test after every image-affecting change.

## 7. Current status

The read-only inventory utility and Live-build staging integration are present on the development branch. The audit now also inspects effective global APT configuration through `apt-config dump` and checks active `deb`/ `deb-src` and deb822 source entries for authentication-bypass options such as `trusted=yes`, `Trusted: yes`, `Allow-Insecure: yes`, and `Allow-Weak: yes`. It flags known unsafe global overrides for unauthenticated repositories, weak/insecure repositories, disabled Release-file freshness checks, and disabled HTTPS peer/host verification. It prints only the relevant APT directive names, not proxy values or credentials. To make `apt-config` read the target root rather than the host, the tool creates a mode-restricted temporary bootstrap file under `TMPDIR` and removes it after collection; it does not change persistent APT configuration. These collectors are read-only: they do not run `apt update`, install packages, change source files, or modify system settings.

The expanded fixture suite contains 13 tests. GitHub Actions run [52199070601](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52199703843) passed on Python 3.11, 3.12, and 3.13, including POSIX shell syntax validation.

This is deliberately a limited configuration audit, not proof of package authenticity. It does not yet enforce an official Debian repository allowlist, verify that each `Signed-By` keyring exists and contains the expected trusted key, verify installed package origins or signatures, or perform a package metadata update. APT defaults that are not explicitly weakened may not appear as explicit overrides; absence of a detected override is not a cryptographic validation. The utility's `SUMMARY: PASS` means its available collectors completed without warnings and no currently implemented finding was detected. It does not prove that the machine is secure. Firewall policy effectiveness, account privilege posture, service exposure, update process, and privacy defaults remain to be independently verified. A complete inventory snapshot has not yet been archived. See [first image validation](BUILD-VALIDATION.md).
