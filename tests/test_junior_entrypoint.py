import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "junior.py"


def run_cli(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(ROOT),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True)


class JuniorEntrypointTests(unittest.TestCase):
    def test_lists_projects(self):
        result = run_cli("projects")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("mlbb\tmasih23kk-max/MLBB", result.stdout)
        self.assertIn("poodineh-school", result.stdout)
        self.assertIn("tropical-fruit-platform", result.stdout)

    def test_show_prints_registry_metadata_only(self):
        result = run_cli("show", "mlbb")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("masih23kk-max/MLBB", result.stdout)
        self.assertIn("Registry metadata only", result.stdout)

    def test_unknown_project_fails_cleanly(self):
        result = run_cli("show", "no-such-project")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Unknown project", result.stderr)

    def test_registry_validation_command(self):
        result = run_cli("validate-registry")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
