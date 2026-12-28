# Qeltrion Read-Only Audit

The `qeltrion-audit` script collects a local system inventory for defensive review. The Live build configuration copies it into `sudo /usr/local/bin/qeltrion-audit` in the next image after `sh build/live/auto/config` is run.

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
/usr/local/bin/qeltrion-audit
~~~

## Collected information

- Distribution, kernel, architecture and root mount.
- Installed Debian package names and versions.
- Active APT source entries and selected deb822 fields.
- Local account names, numeric IDs, login shells, and `sudo`/`wheel` group membership.
- Enabled systemd service units.
- Listening TCP and UDP sockets.
- Available nftables, iptables, and UFW policy inspection output.

Credentials embedded in HTTP(S) APT source URLs are redacted. Password hashes and the password field in `/etc/passwd` are never read into the report. Full personal directories, process command lines, environment variables, and private keys are not collected.

## Interpretation

`SUMMARY: PASS` means the available collectors completed. `SUMMARY: WARN` means one or more optional collectors or permissions were unavailable. Neither result is a security score, vulnerability scan, or proof that the system is secure. In particular, missing firewall tooling means the firewall policy is unknown; it does not mean traffic is blocked.

The audit is read-only with respect to system configuration. It does not install packages, contact a network service, enable or disable services, modify firewall rules, or change network settings. The optional `--output` argument writes only the requested report file.

## Tests

Run the standard-library test suite from the repository root:

~~~sh
python3 -m unittest discover -s tests -v
~~~

The tests use temporary fixture files and stub commands. They check credential/hash redaction, warning behavior when optional tools are missing, report-file permissions and overwrite protection, CLI validation, that only read-only inspection commands are invoked, and that the build configuration stages the audit into the Live image.

The utility has been executed inside the rebuilt QEMU Live image. Running it with administrative privileges completed with `SUMMARY: PASS`. This confirms that the available collectors completed; it is not a security score, vulnerability scan, or proof of an effective firewall policy. The full inventory report has not yet been archived as a project evidence artifact.
