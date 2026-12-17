import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from inspect_project import inspect


class ProjectInspectorTests(unittest.TestCase):
    def test_detects_python_and_skips_cache_dirs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "requirements.txt").write_text("pytest\n", encoding="utf-8")
            (root / "src").mkdir()
            (root / "src" / "app.py").write_text("print('hi')", encoding="utf-8")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "hidden.js").write_text("", encoding="utf-8")
            result = inspect(root)
            self.assertIn("Python", result["detected_stack"])
            self.assertEqual(result["file_count"], 2)
            self.assertTrue(result["read_only"])

    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            result = inspect(Path(temp))
            self.assertEqual(result["file_count"], 0)
            self.assertEqual(result["detected_stack"], [])


if __name__ == "__main__":
    unittest.main()
