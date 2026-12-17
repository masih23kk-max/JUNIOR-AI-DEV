import io
import sys
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import junior


class JuniorDoctorTests(unittest.TestCase):
    @patch("junior.subprocess.run")
    def test_doctor_runs_all_three_checks(self, run):
        run.return_value.returncode = 0
        with patch("sys.argv", ["junior.py", "doctor"]):
            self.assertEqual(junior.main(), 0)
        self.assertEqual(run.call_count, 3)
        commands = [item.args[0] for item in run.call_args_list]
        self.assertTrue(commands[0][1].endswith("check_docs.py"))
        self.assertTrue(commands[1][1].endswith("validate_registry.py"))
        self.assertEqual(commands[2][1:3], ["-m", "unittest"])

    @patch("junior.subprocess.run")
    def test_doctor_returns_failure_when_a_check_fails(self, run):
        run.side_effect = [type("Result", (), {"returncode": 0})(),
                           type("Result", (), {"returncode": 1})(),
                           type("Result", (), {"returncode": 0})()]
        with patch("sys.argv", ["junior.py", "doctor"]):
            self.assertEqual(junior.main(), 1)


class JuniorRegistryCommandTests(unittest.TestCase):
    def test_projects_lists_registry_entries(self):
        output = io.StringIO()
        with patch("sys.argv", ["junior.py", "projects"]), redirect_stdout(output):
            self.assertEqual(junior.main(), 0)
        self.assertIn("mlbb\tmasih23kk-max/MLBB", output.getvalue())
        self.assertIn("poodineh-school\tmasih23kk-max/POODINEH_SCHOOL", output.getvalue())

    def test_show_outputs_metadata_without_remote_inspection(self):
        output = io.StringIO()
        with patch("sys.argv", ["junior.py", "show", "mlbb"]), redirect_stdout(output), patch("junior.subprocess.run") as run:
            self.assertEqual(junior.main(), 0)
        self.assertIn('"id": "mlbb"', output.getvalue())
        self.assertIn("Registry metadata only", output.getvalue())
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
