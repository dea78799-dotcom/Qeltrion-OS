# ADR 0002: Desktop environment for the first graphical prototype

- **Status:** Selected as the first graphical prototype baseline; BIOS and UEFI Desktop guest validation pass in hosted QEMU. Manual input, display, recovery, greeter, and physical-hardware checks remain open.
- **Date:** 2026-12-28
- **Decision owners:** Qeltrion maintainers

## Context

The default Qeltrion Live image boots to a text console. An optional Xfce/X.Org/LightDM variant now boots through BIOS and UEFI in hosted QEMU and passes guest-side X.Org, Xfce session, panel, service-query, and terminal-launch checks. It remains a prototype rather than a finished Qeltrion desktop shell.

The first graphical milestone should provide a stable and lightweight desktop that can be tested in QEMU and on physical amd64 hardware. It should not require Qeltrion to replace the Linux kernel, graphics stack, or display server before the project has a working desktop.

## Decision

Use **Xfce 4.20 on X.Org with LightDM and the GTK greeter** as the first graphical prototype baseline on Debian 13 Trixie.

Initial candidate packages:

- `xfce4` — Xfce desktop metapackage.
- `xserver-xorg` — X.Org server and driver metapackage.
- `lightdm` — graphical display/login manager.
- `lightdm-gtk-greeter` — LightDM login screen.

The normal Desktop manifest contains only the graphical desktop baseline. CI-only guest-test dependencies (`x11-utils`, `procps`, and `xterm`) are kept in `build/desktop-validation/package-list.txt` and staged only when `QELTRION_DESKTOP_VALIDATION=1`; this prevents validation tooling from becoming part of a regular Desktop image.

The package names and availability are confirmed in the official Debian Trixie package archive. The package versions observed on 2026-12-28 were Xfce 4.20.1, LightDM 1.32.0-6+deb13u1, GTK Greeter 2.0.9-1, and X.Org metapackage 1:7.7+24+deb13u1. Package versions can change through Debian security and point updates; the build must use the current signed Trixie repository metadata rather than hard-code these version strings.

This is a **reversible prototype choice**, not a declaration that the Xfce desktop is the finished Qeltrion interface. Qeltrion's own identity, default layout, wallpaper, theme, shortcuts, and graphical Control Center can be developed on top of this reliable baseline. The project should keep the display manager, desktop session, panel, application launcher, and Qeltrion utilities as separable components.

## Rationale

- Xfce is explicitly positioned as a lightweight desktop environment and is available from the selected Trixie archive.
- LightDM is a simple display manager available in Trixie, and the GTK greeter is packaged for amd64.
- The baseline allows early validation of graphical login, session startup, display scaling, input devices, and application discovery without implementing a compositor and desktop shell from scratch.
- The Qeltrion-specific Control Center and read-only system utilities can remain independent of Xfce and later gain graphical frontends.

## Alternatives considered

### labwc-based Wayland session

Debian Trixie provides labwc, a lightweight wlroots-based Wayland stacking compositor inspired by Openbox. It is a reasonable later option for a more custom Qeltrion shell, but labwc is a compositor rather than a complete desktop environment. A complete experience would still require a panel, launcher, notifications, file manager, settings tools, session management, and careful hardware validation.

Keep this option open for a later Qeltrion Wayland prototype after the first graphical desktop is reproducible.

### Build a complete custom desktop shell immediately

Not selected for the first graphical milestone. A custom shell would expand the scope before Qeltrion has a verified graphical session, settings flow, application menu, or tested graphics stack. It can be developed incrementally after the baseline proves reliable.

## Security and reliability constraints

- Do not enable automatic login by default.
- Do not run the desktop session or graphical applications as root.
- Keep the text console and a documented recovery path available if the display manager fails.
- Do not add remote desktop services or network-facing management interfaces as part of the initial desktop milestone.
- Keep Qeltrion Audit read-only and separate from desktop presentation.
- Do not describe a graphical login as validated until it has been exercised in a graphical QEMU test and on at least one physical amd64 system.

## Validation plan

The implementation is isolated behind `build/variants/desktop/package-list.txt` and an explicit `desktop` workflow input. The existing Console image remains the default. The CI validation profile is a separate explicit boolean opt-in (`desktop_validation`, default false) so normal Desktop builds do not receive temporary LightDM autologin or CI-only packages. Hosted BIOS and UEFI guest-session validation passes; the optional Desktop variant is not considered fully user-validated until manual greeter, input, display, recovery, and physical-hardware checks are complete.

- [x] Confirm the Desktop package set builds from the official Debian Trixie repositories in the hosted image workflow.
- [x] Build a separate graphical Live ISO variant without replacing the current console recovery image.
- [x] Verify the X.Org/Xfce session through SeaBIOS and OVMF UEFI in hosted QEMU; LightDM greeter semantics still need manual visual review.
- [x] Verify desktop session startup as an unprivileged user, including the read-only service checks and terminal smoke test.
- [ ] Verify that the terminal utilities and read-only Audit remain available from the graphical session and a TTY.
- [x] Hosted Desktop build and BIOS/UEFI guest-session evidence recorded in run [52503949790](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52503949790); [ ] perform a human review of the greeter and archive a user-facing review record.
- [ ] Test display resolution, keyboard, pointer, shutdown, and restart.
- [ ] Only after these checks pass, decide whether the graphical variant should become the default image.

## Upstream references

Package availability checked on 2026-12-28:

- [Debian Trixie: xfce4](https://packages.debian.org/trixie/xfce4) — Xfce 4.20.1 metapackage; described as a lightweight desktop environment.
- [Debian Trixie: xserver-xorg](https://packages.debian.org/trixie/amd64/xserver-xorg) — X.Org server and driver metapackage.
- [Debian Trixie: lightdm](https://packages.debian.org/trixie/x11/lightdm) — LightDM display manager.
- [Debian Trixie: lightdm-gtk-greeter](https://packages.debian.org/trixie/x11/lightdm-gtk-greeter) — GTK login greeter for LightDM.
- [Debian Trixie: labwc](https://packages.debian.org/trixie/labwc) — lightweight Wayland compositor considered as a future alternative.
