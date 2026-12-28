# Qeltrion OS — Roadmap

This roadmap describes evidence gates, not promised release dates. A phase is complete only when its acceptance criteria have evidence in the repository.

## Phase 0 — Project foundation
**Status:** Drafted; maintainer review remains open.

- [x] Create the public repository.
- [x] Define the initial vision and scope.
- [x] Record the proposed architecture.
- [x] Establish security and contribution principles.
- [x] Select Debian 13 Trixie for the first amd64 prototype.
- [ ] Review and approve the foundation documents.

## Phase 1 — Reproducible Linux image prototype
**Status:** Minimal ISO built and booted in QEMU; source CI is green; first hosted ISO build and artifact validation succeeded. Automated QEMU serial-boot validation is being added.

- [x] Compare Debian Stable and Testing.
- [x] Select Debian 13 Trixie Stable; see [ADR 0001](decisions/0001-debian-base.md).
- [x] Add initial live-build configuration and build guide.
- [x] Check shell syntax and configuration argument forwarding.
- [x] Execute lb config with the Trixie live-build package.
- [x] Build a minimal Live image.
- [x] Boot it in QEMU on x86_64 to a usable Live-user text console.
- [x] Record build environment, package versions, commands, image size, and SHA-256.
- [x] Add a GitHub Actions workflow to build the ISO, verify the audit utility in SquashFS, and upload build evidence; first hosted artifact and checksum verified.
- [ ] Validate the new headless QEMU serial-getty smoke check on the hosted builder.
- [x] Archive a package inventory and build provenance metadata with the hosted ISO artifact.

**Evidence:** [First Live Image Validation](BUILD-VALIDATION.md).

**Exit criteria:** Another developer can reproduce and boot a functionally equivalent test image, with automated checks and inspectable build inputs.

## Phase 2 — Qeltrion identity and security baseline
**Status:** Security baseline design drafted; read-only inventory tool integrated into the Live image and executed successfully in QEMU as root. Broader hardening and security-default verification remain pending.

- [ ] Define project identity and release naming without impersonating Debian.
- [ ] Implement a small, reviewable Qeltrion configuration layer.
- [x] Add a read-only system inventory tool with fixture-based tests.
- [x] Run the audit against the actual QEMU Live image and review its report; root execution completed with `SUMMARY: PASS`.
- [ ] Archive a complete inventory report and assess package, service, account, and APT-source findings.
- [ ] Verify package signature checks and official repository configuration.
- [ ] Document and test privilege, firewall, update, and privacy defaults.
- [ ] Add automated checks for verified security-relevant defaults.
- [ ] Rebuild and repeat the QEMU boot test after each image-affecting change.

**Design:** [Qeltrion Security Baseline v0.1](SECURITY-BASELINE.md).
**Tool:** [Read-only system audit](../scripts/README.md).

**Exit criteria:** Qeltrion-specific changes are isolated, documented, and tested without breaking Debian package management. No security-hardening claim is made without test evidence.

## Phase 3 — Curated defensive environment

- Define tool-selection criteria.
- Select a small set of maintained tools for defensive administration, inspection, incident response, and authorized learning.
- Verify sources, licenses, maintenance status, dependencies, and documentation.
- Test installation, removal, and updates.

**Exit criteria:** Every included tool has a documented purpose, provenance, license, maintenance status, and safe-use guidance.

## Phase 4 — Reliability and security review

- Run boot, installation, update, and recovery tests.
- Check package integrity and repository configuration.
- Review permissions and default services.
- Scan dependencies and triage findings.
- Test documented virtual hardware profiles.
- Fix release-blocking defects and publish known limitations.

**Exit criteria:** The release checklist is complete and test evidence is published.

## Phase 5 — Public alpha

- Publish the image, checksums, build instructions, release notes, and component inventory.
- Clearly label the release as experimental.
- Collect reproducible bug reports and user feedback.
- Establish a regular maintenance and update process.

**Exit criteria:** External users can test the image safely in a virtual machine and report issues using documented procedures.

## Phase 6 — Stable-release assessment

A stable release is considered only after repeated successful releases, sustained security maintenance, documented hardware coverage, reliable updates, and evidence that the project can support its users.

## Priority rule

Reliability, security evidence, and maintainability take priority over adding more tools or visual features. Version numbers and release dates will be assigned only after the build pipeline and release criteria are understood.
