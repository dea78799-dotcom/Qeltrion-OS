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
**Status:** The hosted Desktop ISO build and automated boot-validation workflow passed in [run 52436801726](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52436801726) on 2026-12-29. The ISO reached the Live serial login/getty marker through SeaBIOS (65 seconds) and OVMF UEFI (61 seconds). The Desktop BIOS test reached the X.Org/Xfce guest validation marker and saved the required session screenshot. Source CI [run 52436509753](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52436509753) passed on Python 3.11, 3.12, and 3.13.

**Latest System Core evidence (2026-12-29, source commit `1ff6a4af37d446c50a28934bbc77d29a57ed1e3a`):** Source CI [run 52440300868](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52440300868) passed 111 tests and POSIX shell syntax checks on Python 3.11, 3.12, and 3.13. The latest-source Console ISO [run 52440294562](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52440294562) passed SquashFS integration checks, including byte-for-byte verification of `qeltrion-services`, then booted through SeaBIOS (55 seconds) and OVMF UEFI (53 seconds). The latest-source Desktop ISO [run 52440678648](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52440678648) passed its build and SquashFS checks, booted to the Live serial getty through SeaBIOS (45 seconds) and OVMF UEFI (44 seconds), and reached the guest X.Org/Xfce validation marker with a saved non-uniform session screenshot. The guest validator invokes `qeltrion-services status`, `list`, and `failed` from the unprivileged Xfce session; the overall Desktop PASS marker is emitted only after these checks succeed. Console artifact: [18112040209](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52440294562/artifacts/18112040209). Desktop artifact: [18111244627](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52440678648/artifacts/18111244627). These artifacts have short retention and are scheduled to expire on 2027-01-01. Manual greeter review, keyboard/pointer interaction, physical hardware, and UEFI graphical-session validation remain open.

- [x] Compare Debian Stable and Testing.
- [x] Select Debian 13 Trixie Stable; see [ADR 0001](decisions/0001-debian-base.md).
- [x] Add initial live-build configuration and build guide.
- [x] Check shell syntax and configuration argument forwarding.
- [x] Execute lb config with the Trixie live-build package.
- [x] Build a minimal Live image.
- [x] Boot it in QEMU on x86_64 to a usable Live-user text console.
- [x] Record build environment, package versions, commands, image size, and SHA-256.
- [x] Add a GitHub Actions workflow to build the ISO, verify the audit utility in SquashFS, and upload build evidence; first hosted artifact and checksum verified.
- [x] Validate the headless QEMU serial-console boot through the Live userspace login prompt on the hosted builder.
- [x] Archive a package inventory and build provenance metadata with the hosted ISO artifact.

**Evidence:** [First Live Image Validation](BUILD-VALIDATION.md).

**Exit criteria:** Another developer can reproduce and boot a functionally equivalent test image, with automated checks and inspectable build inputs.

## Phase 2 — Qeltrion identity and security baseline
**Status:** Qeltrion 0.1 identity and the read-only Audit, clock, battery, application inventory, system information, process inventory, and resource monitor are integrated into the Console ISO. The hosted image passed SquashFS utility/identity checks and the QEMU serial-login smoke test in run [52211960751](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52211960751). Latest source CI passed all 79 tests on Python 3.11, 3.12, and 3.13 in run [52294157537](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52294157537); earlier 74-test runs remain historical evidence. Partial APT policy checks are implemented; repository trust, package provenance, and verified NTP configuration remain pending.

- [x] Define Qeltrion 0.1 prototype identity and release naming while clearly identifying Debian 13 Trixie as the base.
- [x] Implement a small, reviewable Live-build identity hook for `/etc/os-release`, hostname, console banners, and ISO metadata.
- [ ] Expand the Qeltrion configuration layer beyond prototype identity defaults.
- [x] Add `qeltrion-time` for local/UTC clock status, Unix timestamp, NTP synchronization reporting, and timestamp-difference calculations.
- [ ] Select, configure, and verify the default time-synchronization service for Live sessions and installed systems; do not claim synchronization until confirmed at runtime.
- [x] Add a read-only system inventory tool with fixture-based tests.
- [x] Run the initial audit against the actual QEMU Live image as root; the initial collectors completed with `SUMMARY: PASS`.
- [x] Inspect effective global APT policy and active `deb`/ `deb-src` and deb822 source options for known authentication-bypass overrides.
- [x] Add fixture coverage for safe/insecure APT configuration, source overrides, and credential non-disclosure.
- [x] Verify the 70-test source suite on Python 3.11, 3.12, and 3.13 in GitHub Actions (run 52211342255).
- [x] Verify the expanded 74-test suite, including optional desktop variant staging and validation, on Python 3.11, 3.12, and 3.13 (run 52212316726).
- [x] Build the branded Console ISO, verify Qeltrion utility scripts and identity metadata inside SquashFS, and pass the hosted QEMU serial-login smoke test (run 52211960751).
- [ ] Archive a complete audit report from the current APT-aware image and assess package, service, account, and source findings.
- [ ] Extend the read-only Audit gradually: verify the official Debian repository allowlist, `Signed-By` keyring presence, and package-source evidence. Keep key trust and package provenance claims conservative until independently verified.
- [ ] Document and test privilege, firewall, update, and privacy defaults.
- [ ] Extend automated checks only when each security property has a reliable, testable definition.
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

### Current command-line system utilities

- [x] Add qeltrion-battery to report battery state and external power using Linux power-supply sysfs.
- [x] Add qeltrion-apps to list visible installed desktop application entries without launching them.
- [x] Add qeltrion-control as a terminal menu for Battery, Applications, Time, System Information, Process Inventory, Resource Monitor, Service Status, and read-only Audit utilities.
- [x] Add qeltrion-info to report OS identity, kernel, architecture, uptime, memory, and root filesystem capacity.
- [x] Add qeltrion-processes for a read-only PID, process-name, state, and resident-memory inventory; do not expose command lines or environment variables.
- [x] Add qeltrion-resources for CPU utilization, logical CPU count, load averages, RAM/swap, root filesystem capacity, and uptime, with a terminal watch mode.
- [x] Add qeltrion-services for read-only systemd state, service-unit inventory, and failed-unit inventory; keep all service mutation operations out of V1.
- [x] Verify qeltrion-services status/list/failed from the unprivileged QEMU Xfce guest before the final Desktop PASS marker (latest-source run 52440678648; artifact 18111244627).
- [x] Confirm all 79 unit tests on Python 3.11, 3.12, and 3.13 (GitHub Actions run [52294157537](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52294157537)).
- [x] Verify the Qeltrion utility scripts and identity metadata inside the generated Console SquashFS and pass the QEMU boot smoke test (run 52211960751).
- [x] Add an opt-in graphical Live ISO package variant using Xfce, X.Org, and LightDM; keep the default Console package set unchanged.
- [x] Build the first opt-in Desktop ISO and verify the graphical packages inside SquashFS (run [52214662275](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52214662275)).
- [x] Run the updated Desktop workflow and observe the LightDM service-start marker in QEMU (run [52291956484](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52291956484)).
- [ ] Visually inspect the optional LightDM greeter screenshot; the automated non-uniform screenshot check applies to the Xfce session frame and does not identify the greeter semantically.
- [ ] Verify keyboard/pointer interaction, display resolution, TTY recovery, and physical amd64 hardware compatibility.
- [x] Add full optical-ISO QEMU boot tests through SeaBIOS and OVMF UEFI firmware; both reached the Live serial login/getty marker in run 52436801726.
- [x] Validate the optional Desktop guest session in QEMU: X.Org, LightDM, Xfce session/panel, xterm launch, and required Xfce-session screenshot check (run 52436801726).
- [ ] Design and implement Qeltrion-specific theme, desktop defaults, application launcher, and graphical Control Center after manual desktop interaction checks.
