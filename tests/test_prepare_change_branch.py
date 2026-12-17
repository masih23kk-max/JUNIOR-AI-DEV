import sys
import tempfile
import subprocess
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from prepare_change_branch import normalize_branch_name, prepare_branch


class BranchPreparationTests(unittest.TestCase):
    def test_normalizes_task(self):
        self.assertEqual(normalize_branch_name("Add Login Screen"), "junior/add-login-screen")

    def test_rejects_non_repository(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(RuntimeError):
                prepare_branch(Path(temp), "sample task")

    def test_rejects_dirty_repository(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            subprocess.run(["git", "init", "-b", "main", str(root)], check=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            (root / "untracked.txt").write_text("dirty", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "not clean"):
                prepare_branch(root, "sample task")


if __name__ == "__main__":
    unittest.main()
