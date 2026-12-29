# Qeltrion Scripts

## Read-only Audit

The `qeltrion-audit` script collects a local system inventory for defensive review. The Live build configuration copies it into `/usr/local/bin/qeltrion-audit` in the next image after `sh build/live/auto/config` is run.

## Run from the repository

~~~sh
sh scripts/qeltrion-audit
~~~

Save a report to a new file:

~~~sh
sh scripts/qeltrion-audit --output qeltrion-audit.txt
~~~

The report file is created with permissions restricted by `umask 077`, and the tool refuses to overwrite an existing path. Run with elevated privileges only when necessary to obtain complete service, socket, or firewall information. The audit does not call `sudo` automatically.

## Run inside a rebuilt Qeltrion Live image

~~~sh
sudo /usr/local/bin/qeltrion-audit
~~~

## Collected information

- Distribution, kernel, architecture and root mount.
- Installed Debian package names and versions.
- Active APT source entries and selected deb822 fields.
- Effective global APT settings relevant to repository authentication, Release metadata freshness, and HTTPS certificate verification.
- Active `deb`/`deb-src` and deb822 source options that can bypass repository authentication.
- Local account names, numeric IDs, login shells, and `sudo`/`wheel` group membership.
- Enabled systemd service units.
- Listening TCP and UDP sockets.
- Available nftables, iptables, and UFW policy inspection output.

Credentials embedded in HTTP(S) APT source URLs are redacted. Password hashes and the password field in `/etc/passwd` are never read into the report. Full personal directories, process command lines, environment variables, and private keys are not collected.

## Interpretation

`SUMMARY: PASS` means the available collectors completed without warnings and no currently implemented security finding was detected. `SUMMARY: WARN` means one or more collectors or permissions were unavailable, so the result may be incomplete. `SUMMARY: FAIL` means a known insecure APT configuration override was detected. None of these results is a security score, vulnerability scan, or proof that the system is secure. In particular, missing firewall tooling means the firewall policy is unknown; it does not mean traffic is blocked. Exit status is `0` for PASS or WARN, `1` when a known finding is reported, and `2` for invalid arguments or report-file errors.

The APT checks create a temporary mode-restricted bootstrap file under `TMPDIR` so `apt-config dump` reads the target root's APT configuration rather than the host's configuration; the file is removed after collection. The checks read source files and do not run `apt update`, download repository metadata, install packages, or modify persistent APT configuration. The audit does not contact a network service, enable or disable services, modify firewall rules, or change network settings. The optional `--output` argument writes only the requested report file.

APT limitations: these checks detect selected known insecure overrides, but do not yet enforce an official Debian repository allowlist, validate `Signed-By` keyring existence or trust, verify installed package origins/signatures, or prove repository authenticity. A clean result is not cryptographic verification.

## Tests

Run the standard-library test suite from the repository root:

~~~sh
python3 -m unittest discover -s tests -v
~~~

The standard-library test suite uses temporary fixture files and stub commands. They cover credential/hash redaction, safe and unsafe APT configuration, APT source authentication-bypass options in both traditional and deb822 formats, warning behavior when optional tools are missing, report-file permissions and overwrite protection, CLI validation, read-only command use, Live-build staging, Qeltrion identity behavior, clock status, timestamp differences, battery sysfs reporting, desktop-entry filtering, process inventory parsing and privacy boundaries, resource sampling and fallback behavior, optional desktop-variant staging, and QEMU smoke-helper behavior. GitHub Actions runs the full suite on Python 3.11, 3.12, and 3.13. The Audit tests also verify that a detected insecure APT override produces a non-zero exit status.

The utility has been executed inside the rebuilt QEMU Live image. Running it with administrative privileges completed with `SUMMARY: PASS`. This confirms that the available collectors completed; it is not a security score, vulnerability scan, or proof of an effective firewall policy. The full inventory report has not yet been archived as a project evidence artifact.

## Automated QEMU Live boot smoke test

The build workflow uses `scripts/qeltrion-qemu-smoke` to extract the kernel and initrd paths from the ISO's GRUB configuration, boot them with the ISO attached as a CD-ROM, and wait for the serial getty readiness marker. It runs headlessly with QEMU TCG and writes the serial output to the artifact log.

This direct-kernel smoke test validates the kernel, initrd, Live root filesystem discovery, and userspace reaching a serial getty. It deliberately bypasses the BIOS/UEFI firmware and GRUB/ISOLINUX menus, so it does not replace the separate ISO bootloader test in QEMU.

The helper requires `xorriso` and `qemu-system-x86`. Its fixture tests use stub commands and do not require QEMU itself.


## Build-time OS identity hook

The `qeltrion-identity` script is installed by `build/live/auto/config` as:

`config/hooks/live/0100-qeltrion-identity.hook.chroot`

Debian Live runs this hook inside the image chroot after package and chroot configuration. It sets the prototype's `/etc/os-release`, `/etc/hostname`, `/etc/issue`, and `/etc/issue.net`, and preserves the upstream `/usr/lib/os-release` file. The identity reports `ID=qeltrion`, `ID_LIKE=debian`, and the Debian base as Trixie. `DEBIAN_CODENAME=trixie` is a Qeltrion-specific metadata key.

The hook is build-time configuration, not a command to run on the host computer. During normal image construction, Live-build invokes it with no arguments so it targets the image chroot. Its optional absolute-root argument exists for isolated fixture tests; tests use a temporary directory and do not write to the host's `/etc`.

The ISO application label and volume identifier are also set to Qeltrion prototype values. A hosted ISO build must verify the final metadata inside SquashFS before the identity layer is considered image-validated.


## Qeltrion Time

The `qeltrion-time` utility is installed at `/usr/local/bin/qeltrion-time`. It provides a read-only view of the current local time, UTC time, Unix timestamp, and systemd's NTP-synchronization state.

Show the current clock status:

~~~sh
qeltrion-time status
~~~

Calculate the difference between two timestamps:

~~~sh
qeltrion-time diff "2026-12-28T08:00:00+07:00" "2026-12-28T09:30:00+07:00"
~~~

The output includes the signed difference in hours, minutes, and seconds, plus total seconds. Use ISO 8601 timestamps with explicit UTC offsets to avoid ambiguity around time zones and daylight-saving transitions.

This utility does not set the clock, configure NTP, or replace the Linux kernel clock, the hardware real-time clock, or a time-synchronization service. The underlying Debian system provides timekeeping; this command exposes useful status and duration calculations. NTP state is reported as unknown when `timedatectl` is unavailable or cannot report synchronization.

Run the fixture tests with:

~~~sh
python3 -m unittest tests.test_time -v
~~~


## Qeltrion Battery

The read-only `qeltrion-battery` command reports battery capacity and status from Linux power-supply sysfs entries, and whether an external AC/USB power source is connected.

~~~sh
qeltrion-battery status
~~~

It reads `/sys/class/power_supply`; systems without a battery report that no battery was detected. The command does not change power profiles, charging limits, firmware settings, or hardware state. A fixture-only `QELTRION_POWER_SUPPLY_ROOT` environment variable is used by tests.

## Qeltrion Applications

The read-only `qeltrion-apps` command lists visible desktop application entries from `/usr/share/applications`.

~~~sh
qeltrion-apps list
~~~

Only `.desktop` entries with `Type=Application` and a visible `Name=` are listed. Entries marked `Hidden=true` or `NoDisplay=true` are omitted. The command never executes or evaluates a desktop entry's `Exec=` field. The inventory may be empty in the current minimal text-console image because no desktop environment or application collection is installed. A fixture-only `QELTRION_APPLICATIONS_DIR` environment variable is used by tests.

These commands provide text-console diagnostics, not a graphical battery indicator or application launcher. A desktop shell and graphical application menu remain future design work.


## Qeltrion Control Center

The terminal-based `qeltrion-control` menu provides one entry point for the existing read-only system utilities.

~~~sh
qeltrion-control
~~~

Menu actions:
- Battery status via `qeltrion-battery status`.
- Installed desktop-entry inventory via `qeltrion-apps list`.
- Clock and NTP status via `qeltrion-time status`.
- System inventory via `qeltrion-audit`.
- System overview via `qeltrion-info status`.
- Running-process inventory via `qeltrion-processes list`.
- CPU, memory, swap, disk, and uptime metrics via `qeltrion-resources status`.
- Service-manager state via `qeltrion-services status`.

The menu checks whether each utility is installed before invoking it, reports unavailable commands, and continues after a utility returns a non-zero status. It does not elevate privileges, install packages, change settings, or launch desktop applications. It is a text menu, not a graphical desktop shell.


## Qeltrion System Information

The read-only `qeltrion-info` command displays a concise system overview:

~~~sh
qeltrion-info status
~~~

It reports distribution name/version, operating-system type, kernel release, architecture, uptime, total/available memory, and root filesystem capacity. Values are read from `/etc/os-release`, `uname`, `/proc/uptime`, `/proc/meminfo`, and `df`. Missing data is reported as unavailable or unknown. It does not change system settings or collect process command lines, environment variables, or personal files.

The `QELTRION_ROOT` environment variable is intended for isolated fixture tests; normal use reads the running system root.


## Qeltrion Process Inventory

The read-only `qeltrion-processes` utility lists process metadata from Linux `/proc`:

~~~sh
qeltrion-processes list
~~~

The inventory contains PID, process name, process state, and resident memory (VmRSS). If the kernel does not provide VmRSS for a process, memory is shown as unknown. The command does not read or display process command lines or environment variables, and it does not signal, stop, or modify processes. It is an inventory tool, not a task manager with CPU graphs or process controls.

The `QELTRION_PROC_ROOT` environment variable is reserved for isolated fixture tests. Normal use reads `/proc`. The utility is also available as option 6 in Qeltrion Control Center.


## Qeltrion Resource Monitor

The read-only `qeltrion-resources` utility reports a system resource snapshot:

~~~sh
qeltrion-resources status
~~~

The snapshot includes CPU utilization measured from two Linux `/proc/stat` samples, logical CPU count, 1/5/15-minute load averages, total/available/used RAM, swap usage, root filesystem capacity, and system uptime. If counters are missing or do not provide a valid delta, CPU utilization is reported as unavailable rather than guessed.

For a continuously refreshed terminal view:

~~~sh
qeltrion-resources watch
qeltrion-resources watch 5
~~~

The watch interval is an integer from 1 to 60 seconds. Each CPU utilization reading takes an additional one-second sampling interval. The tool only reads system metrics; it does not change CPU frequency, memory, swap, storage, power settings, or running processes. It is a terminal monitor, not yet a graphical dashboard.

The `QELTRION_ROOT` and `QELTRION_PROC_ROOT` environment variables are intended for isolated fixture tests. Normal use reads the running system. The tool is available as option 7 in Qeltrion Control Center.


## Optional graphical desktop image variant

The normal Live image remains text-console-only. The optional desktop package set is kept separate so routine builds and recovery images do not silently install a graphical stack.

The first graphical prototype package set is Xfce on X.Org with LightDM and its GTK greeter. To request this variant in GitHub Actions, open the Qeltrion Live ISO Builder workflow, choose `desktop` in the `variant` input, and run the workflow. The default `console` variant does not stage these packages.

Hosted Desktop validation now boots the optical ISO through both SeaBIOS and OVMF UEFI. Each graphical session verifies X.Org/Xfce, the panel, LightDM, the terminal launch, read-only system-service queries from the unprivileged guest, and a required non-uniform Xfce-session screenshot. Latest-source evidence: [Desktop workflow run 52445002627](https://github.com/dea78799-dotcom/Qeltrion-OS/actions/runs/52445002627) passed both the BIOS and UEFI guest sessions. The LightDM greeter screenshot still needs human visual review; keyboard/pointer interaction, display-resolution changes, TTY recovery, and physical hardware remain outside the automated V1 checks. See [Boot Validation V1](../build/live/BOOT-VALIDATION-V1.md) and [ADR 0002](../docs/decisions/0002-desktop-environment.md).


## Qeltrion Services

The read-only `qeltrion-services` utility reports the service-manager state and lists systemd service units:

```sh
qeltrion-services status
qeltrion-services list
qeltrion-services failed
```

- `status` reports systemd's overall state. A `degraded` state is displayed as a warning rather than hidden as a command failure.
- `list` lists loaded service units, including inactive units.
- `failed` lists failed service units.

The utility delegates inspection to Debian's existing `systemctl`; it is not a new init system or service manager. V1 is strictly read-only: start, stop, restart, enable, and disable operations are not implemented. When systemd or its system bus is unavailable, the command reports an error instead of presenting the system as healthy. The `QELTRION_SYSTEMCTL` environment variable is intended for isolated fixture tests.
