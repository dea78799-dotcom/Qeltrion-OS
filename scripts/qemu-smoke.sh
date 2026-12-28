#!/bin/sh
set -eu

if [ "$#" -ne 1 ]; then
    printf 'Usage: %s KERNEL_ELF\n' "$(basename "$0")" >&2
    exit 2
fi

KERNEL_ELF=$1
QEMU_BIN=${QEMU_BIN:-qemu-system-aarch64}
TIMEOUT_SECONDS=${TIMEOUT_SECONDS:-15}

case "$TIMEOUT_SECONDS" in
    ''|*[!0-9]*)
        printf 'ERROR: TIMEOUT_SECONDS must be a positive integer.\n' >&2
        exit 2
        ;;
esac
if [ "$TIMEOUT_SECONDS" -lt 1 ]; then
    printf 'ERROR: TIMEOUT_SECONDS must be greater than zero.\n' >&2
    exit 2
fi

if [ ! -s "$KERNEL_ELF" ]; then
    printf 'ERROR: kernel ELF not found or empty: %s\n' "$KERNEL_ELF" >&2
    exit 2
fi
if ! command -v "$QEMU_BIN" >/dev/null 2>&1; then
    printf 'ERROR: QEMU executable not found: %s\n' "$QEMU_BIN" >&2
    exit 2
fi
if ! command -v timeout >/dev/null 2>&1; then
    printf 'ERROR: timeout command is required.\n' >&2
    exit 2
fi

LOG_FILE=$(mktemp "${TMPDIR:-/tmp}/qeltrion-qemu.XXXXXX")
cleanup() {
    rm -f "$LOG_FILE"
}
trap cleanup 0
trap 'exit 1' HUP INT TERM

printf 'Running Qeltrion ARM64 kernel in QEMU (timeout=%ss).\n' "$TIMEOUT_SECONDS"

set +e
timeout "$TIMEOUT_SECONDS" "$QEMU_BIN" \
    -machine virt,gic-version=3,virtualization=off,secure=off \
    -cpu cortex-a57 \
    -m 512M \
    -nic none \
    -kernel "$KERNEL_ELF" \
    -display none \
    -serial stdio \
    -monitor none \
    -no-reboot \
    -no-shutdown >"$LOG_FILE" 2>&1
QEMU_STATUS=$?
set -e

cat "$LOG_FILE"

if tr -d '\\015' < "$LOG_FILE" | grep -Fqx 'QELTRION_BOOT_OK'; then
    printf 'PASS: Qeltrion ARM64 boot marker observed.\n'
    exit 0
fi

if [ "$QEMU_STATUS" -eq 124 ]; then
    printf 'ERROR: QEMU timed out without reaching QELTRION_BOOT_OK.\n' >&2
else
    printf 'ERROR: QEMU exited with status %s without reaching QELTRION_BOOT_OK.\n' "$QEMU_STATUS" >&2
fi
exit 1
