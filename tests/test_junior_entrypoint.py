import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "junior.py"


class JuniorEntrypointTests(unittest.TestCase):
    def test_lists_projects(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "projects"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                universal_newlines=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("mlbb\tmasih23kk-max/MLBB", result.stdout)
        self.assertIn("poodineh-school", result.stdout)

    def test_unknown_project_fails(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "inspect", "no-such-project"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                universal_newlines=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Unknown project", result.stderr)


if __name__ == "__main__":
    unittest.main()
