# Qeltrion OS — Roadmap

This roadmap describes gates, not promised release dates. A phase is complete only when its acceptance criteria have evidence in the repository.

## Phase 0 — Project foundation
**Status:** Documentation drafted; awaiting maintainer review.

- [x] Create the public repository.
- [x] Define the initial vision and scope.
- [x] Record the proposed architecture.
- [x] Establish the security and contribution principles.
- [x] Research and select the Debian base for the first prototype.
- [ ] Review and approve the foundation documents.

**Exit criteria:** Scope, project status, architecture constraints, and first prototype target are documented and reviewed.

## Phase 1 — Reproducible Linux image prototype
**Status:** In progress — base and initial build configuration selected; image not yet built or boot-tested.

- [x] Compare Debian Stable and Testing using current upstream documentation.
- [x] Select Debian 13 Trixie Stable for the first amd64 prototype; see [ADR 0001](decisions/0001-debian-base.md).
- [x] Add an initial `live-build` configuration and build guide under `build/live/`.
- [x] Check shell syntax and configuration argument forwarding.
- [ ] Execute `lb config` with the actual Trixie `live-build` package.
- [ ] Build a minimal Live image.
- [ ] Run it in QEMU on x86_64.
- [ ] Record the build environment, package versions, and exact commands.
- [ ] Add automated image and boot smoke checks.
- [ ] Publish a checksum and component inventory for test artifacts.

**Exit criteria:** Another developer can follow the instructions to produce and boot a functionally equivalent test image. No custom security tool collection is required yet.

## Phase 2 — Qeltrion system identity and baseline

- Add project branding and an identifiable release name.
- Introduce a small, reviewable Qeltrion configuration package.
- Document user, privilege, update, firewall, and privacy defaults.
- Test upgrades and recovery from configuration errors.

**Exit criteria:** Qeltrion-specific changes are isolated, documented, and tested without breaking the upstream package-management model.

## Phase 3 — Curated defensive environment

- Define tool-selection criteria.
- Select a small set of maintained tools for defensive administration, inspection, incident response, and authorized learning.
- Verify sources, licenses, maintenance status, dependencies, and documentation.
- Test installation, removal, and updates.

**Exit criteria:** Each included tool has a documented purpose, provenance, license, maintenance status, and safe-use guidance.

## Phase 4 — Reliability and security review

- Run boot, installation, update, and recovery tests.
- Check package integrity and repository configuration.
- Review permissions and default services.
- Scan dependencies and triage findings.
- Test on a documented set of virtual hardware profiles.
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

Reliability and maintainability take priority over adding more tools or visual features. Dates and version numbers will be assigned only after the build pipeline and release criteria are understood.
