import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_task import validate


COMPLETE = """- **Project/repository:** sample/repo
- **Task type:** feature
- **Goal:** Add a feature
- **Current behavior:** Missing
- **Desired behavior:** Feature works
- **Constraints:** Free tools only
- **Acceptance criteria:**
  - [ ] Feature is tested
- **Permission:** inspect / edit / test
"""


class ValidateTaskTests(unittest.TestCase):
    def test_complete_request(self):
        self.assertEqual(validate(COMPLETE), [])

    def test_acceptance_criteria_can_be_a_checklist(self):
                request = "- **Acceptance criteria:**\n  - [ ] App starts successfully\n- **Permission:** inspect"
        self.assertNotIn("Acceptance criteria", validate(request))

    def test_reports_blank_fields(self):
        missing = validate("- **Project/repository:**\n- **Goal:**\n")
        self.assertIn("Project/repository", missing)
        self.assertIn("Goal", missing)
        self.assertIn("Acceptance criteria", missing)
        self.assertIn("At least one acceptance-criteria checkbox", missing)


if __name__ == "__main__":
    unittest.main()
