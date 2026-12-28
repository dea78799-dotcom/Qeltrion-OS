import os
import pathlib
import subprocess
import tempfile
import unittest

SOURCE_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = SOURCE_ROOT / "scripts/qeltrion-apps"


class QeltrionApplicationsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.env = os.environ.copy()
        self.env["QELTRION_APPLICATIONS_DIR"] = str(self.root)

    def desktop(self, filename, content):
        (self.root / filename).write_text(content, encoding="utf-8")

    def run_cli(self, *args):
        return subprocess.run(
            ["sh", str(SCRIPT), *args],
            env=self.env,
            text=True,
            capture_output=True,
        )

    def test_lists_visible_desktop_applications(self):
        self.desktop(
            "org.example.Editor.desktop",
            "[Desktop Entry]\nType=Application\nName=Text Editor\nExec=example-editor\n",
        )
        self.desktop(
            "org.example.Calculator.desktop",
            "[Desktop Entry]\nType=Application\nName=Calculator\nExec=example-calc\n",
        )
        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Applications found: 2", result.stdout)
        self.assertIn("Calculator", result.stdout)
        self.assertIn("Text Editor", result.stdout)
        self.assertLess(result.stdout.index("Calculator"), result.stdout.index("Text Editor"))

    def test_hides_no_display_and_hidden_entries(self):
        self.desktop(
            "hidden.desktop",
            "[Desktop Entry]\nType=Application\nName=Hidden Tool\nHidden=true\n",
        )
        self.desktop(
            "nodisplay.desktop",
            "[Desktop Entry]\nType=Application\nName=Internal Helper\nNoDisplay=true\n",
        )
        self.desktop(
            "link.desktop",
            "[Desktop Entry]\nType=Link\nName=Web Link\n",
        )
        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Applications found: 0", result.stdout)
        self.assertNotIn("Hidden Tool", result.stdout)
        self.assertNotIn("Internal Helper", result.stdout)
        self.assertNotIn("Web Link", result.stdout)

    def test_does_not_execute_or_print_desktop_exec_commands(self):
        self.desktop(
            "unsafe-looking.desktop",
            "[Desktop Entry]\nType=Application\nName=Safe Display\nExec=touch /tmp/should-not-exist\n",
        )
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Safe Display", result.stdout)
        self.assertNotIn("touch", result.stdout)
        self.assertNotIn("Exec=", result.stdout)

    def test_handles_missing_application_directory(self):
        self.env["QELTRION_APPLICATIONS_DIR"] = str(self.root / "missing")
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Applications found: 0", result.stdout)

    def test_rejects_unknown_command(self):
        result = self.run_cli("launch")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown command", result.stderr)


if __name__ == "__main__":
    unittest.main()
