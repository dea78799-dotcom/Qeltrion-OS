import os
import pathlib
import subprocess
import tempfile
import unittest

SOURCE_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = SOURCE_ROOT / "scripts/qeltrion-battery"


class QeltrionBatteryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.env = os.environ.copy()
        self.env["QELTRION_POWER_SUPPLY_ROOT"] = str(self.root)

    def supply(self, name, values):
        directory = self.root / name
        directory.mkdir(parents=True, exist_ok=True)
        for key, value in values.items():
            (directory / key).write_text(value + "\n", encoding="utf-8")
        return directory

    def run_cli(self, *args):
        return subprocess.run(
            ["sh", str(SCRIPT), *args],
            env=self.env,
            text=True,
            capture_output=True,
        )

    def test_shows_battery_capacity_status_and_connected_ac_power(self):
        self.supply("BAT0", {"type": "Battery", "capacity": "87", "status": "Discharging"})
        self.supply("AC", {"type": "Mains", "online": "1"})
        result = self.run_cli("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Battery: BAT0", result.stdout)
        self.assertIn("Charge: 87%", result.stdout)
        self.assertIn("Status: Discharging", result.stdout)
        self.assertIn("Power source: AC adapter connected", result.stdout)

    def test_reports_missing_battery_without_failing(self):
        result = self.run_cli("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Battery: not detected", result.stdout)

    def test_reports_unknown_capacity_when_capacity_is_missing_or_invalid(self):
        self.supply("BAT0", {"type": "Battery", "capacity": "not-a-number", "status": "Unknown"})
        result = self.run_cli("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Charge: unknown", result.stdout)
        self.assertIn("Status: Unknown", result.stdout)

    def test_detects_battery_power_when_no_external_power_is_connected(self):
        self.supply("BAT0", {"type": "Battery", "capacity": "42", "status": "Discharging"})
        self.supply("AC", {"type": "Mains", "online": "0"})
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Power source: battery", result.stdout)

    def test_rejects_unknown_command(self):
        result = self.run_cli("erase")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown command", result.stderr)


if __name__ == "__main__":
    unittest.main()
