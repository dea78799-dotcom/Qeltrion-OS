# Qeltrion OS Security Policy

## Project status

Qeltrion OS is an experimental Debian-based prototype. Its first minimal Debian Live image has booted to a text console in QEMU. It is not a supported production release and has not undergone a security audit. Do not rely on it to protect sensitive data or use it as the sole security boundary for important systems.

The proposed security requirements are tracked in [Qeltrion Security Baseline v0.1](docs/SECURITY-BASELINE.md). They are design requirements, not implemented guarantees.

## Scope

The project is intended for defensive security, privacy-conscious computing, system administration, and authorized security education.

Use Qeltrion and any included tools only on devices, accounts, networks, and environments that you own or are explicitly authorized to assess.

## Security design expectations

- Prefer supported upstream packages and timely security updates.
- Use least privilege and avoid unnecessary services.
- Preserve package signature verification and verify release checksums.
- Review tool provenance, licenses, and maintenance status.
- Publish known limitations and release test evidence.
- Never commit passwords, tokens, private keys, recovery codes, or personal data.
- Do not claim a security feature is present until it is implemented and verified.

## Reporting a vulnerability

Please do not publish sensitive vulnerability details, credentials, or proof-of-concept material in a public issue.

Use GitHub's private vulnerability reporting feature for this repository when it is available. If private reporting is not enabled, request a private reporting channel from the maintainer without posting exploit details publicly.

A useful report includes the affected revision or release, affected component, impact, reproduction conditions, and any suggested mitigation. Avoid including real user data.

## Supported versions

No Qeltrion release is currently supported. Once releases exist, this section will identify the supported versions and their maintenance windows.

## Responsible use

Qeltrion is not a guarantee of security or anonymity. Security depends on configuration, updates, hardware, user behavior, and the systems with which it interacts.
