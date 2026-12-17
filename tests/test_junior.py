import sys
import unittest
from pathlib import Path
from unittest.mock import patch, call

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


if __name__ == "__main__":
    unittest.main()
