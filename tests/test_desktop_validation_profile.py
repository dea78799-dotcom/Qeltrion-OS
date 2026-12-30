import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "build-live-image.yml"


class DesktopValidationProfileTests(unittest.TestCase):
    def test_manual_desktop_build_does_not_enable_ci_autologin_by_default(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        dispatch = workflow.split("  workflow_dispatch:", 1)[1].split("\npermissions:", 1)[0]

        self.assertIn("desktop_validation:", dispatch)
        self.assertIn("type: boolean", dispatch)
        self.assertIn("default: false", dispatch)
        self.assertIn(
            "inputs.variant == 'desktop' && inputs.desktop_validation && '1' || '0'",
            workflow,
        )


if __name__ == "__main__":
    unittest.main()
