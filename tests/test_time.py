import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qeltrion-time"


class QeltrionTimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.bin = pathlib.Path(self.temp.name) / "bin"
        self.bin.mkdir()
        self.log = pathlib.Path(self.temp.name) / "commands.log"
        date = self.bin / "date"
        date.write_text(
            """#!/bin/sh
printf 'date %s\\n' "$*" >> "$QELTRION_TIME_TEST_LOG"
if [ "$1" = "-d" ] && [ "$3" = "+%s" ]; then
    case "$2" in
        "2026-12-28T08:00:00+07:00") printf '1798419600\\n' ;;
        "2026-12-28T09:30:00+07:00") printf '1798425000\\n' ;;
        "2026-12-28T07:00:00+07:00") printf '1798416000\\n' ;;
        *) exit 1 ;;
    esac
    exit 0
fi
case "$*" in
    "+%Y-%m-%d %H:%M:%S %Z %z") printf '2026-12-28 08:52:00 +07 +0700\\n' ;;
    "-u +%Y-%m-%d %H:%M:%S UTC") printf '2026-12-28 01:52:00 UTC\\n' ;;
    "+%s") printf '1798422720\\n' ;;
    *) exit 2 ;;
esac
""",
            encoding="utf-8",
        )
        date.chmod(0o755)
        timedatectl = self.bin / "timedatectl"
        timedatectl.write_text(
            """#!/bin/sh
printf 'timedatectl %s\\n' "$*" >> "$QELTRION_TIME_TEST_LOG"
if [ "$1" = "show" ] && [ "$2" = "--property=NTPSynchronized" ]; then
    printf 'NTPSynchronized=%s\\n' "${QELTRION_TIME_SYNC:-yes}"
    exit 0
fi
exit 2
""",
            encoding="utf-8",
        )
        timedatectl.chmod(0o755)

    def _run(self, *args, sync="yes"):
        env = os.environ.copy()
        env["PATH"] = str(self.bin) + os.pathsep + env.get("PATH", "")
        env["QELTRION_TIME_TEST_LOG"] = str(self.log)
        env["QELTRION_TIME_SYNC"] = sync
        return subprocess.run(
            ["/bin/sh", str(SCRIPT), *args],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

    def test_status_reports_local_utc_epoch_and_ntp_state(self):
        result = self._run("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Local time: 2026-12-28 08:52:00 +07 +0700", result.stdout)
        self.assertIn("UTC time: 2026-12-28 01:52:00 UTC", result.stdout)
        self.assertIn("Unix timestamp: 1798422720", result.stdout)
        self.assertIn("NTP synchronization: synchronized", result.stdout)

    def test_status_does_not_claim_ntp_sync_when_not_synchronized(self):
        result = self._run("status", sync="no")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("NTP synchronization: not synchronized", result.stdout)

    def test_diff_calculates_elapsed_time(self):
        result = self._run(
            "diff",
            "2026-12-28T08:00:00+07:00",
            "2026-12-28T09:30:00+07:00",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Difference: 01:30:00", result.stdout)
        self.assertIn("Total seconds: 5400", result.stdout)

    def test_diff_preserves_negative_direction(self):
        result = self._run(
            "diff",
            "2026-12-28T09:30:00+07:00",
            "2026-12-28T08:00:00+07:00",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Difference: -01:30:00", result.stdout)
        self.assertIn("Total seconds: -5400", result.stdout)

    def test_diff_rejects_unparseable_timestamps(self):
        result = self._run("diff", "not-a-date", "also-not-a-date")
        self.assertEqual(result.returncode, 2)
        self.assertIn("could not parse", result.stderr.lower())

    def test_rejects_unknown_command(self):
        result = self._run("set-clock")
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage:", result.stderr.lower())


if __name__ == "__main__":
    unittest.main()
