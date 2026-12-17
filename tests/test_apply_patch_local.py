import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from apply_patch_local import validate_patch_text


class PatchValidationTests(unittest.TestCase):
    def test_accepts_normal_unified_diff(self):
        patch = "diff --git a/src/example.py b/src/example.py\n--- a/src/example.py\n+++ b/src/example.py\n@@ -1 +1 @@\n-old\n+new\n"
        validate_patch_text(patch)

    def test_rejects_parent_traversal(self):
        patch = "diff --git a/../outside.txt b/../outside.txt\n"
        with self.assertRaisesRegex(ValueError, "traversal"):
            validate_patch_text(patch)

    def test_rejects_absolute_path(self):
        patch = "diff --git a/C:/outside.txt b/C:/outside.txt\n"
        with self.assertRaisesRegex(ValueError, "Absolute"):
            validate_patch_text(patch)

    def test_rejects_binary_patch(self):
        patch = "diff --git a/file.bin b/file.bin\nGIT binary patch\n"
        with self.assertRaisesRegex(ValueError, "Binary"):
            validate_patch_text(patch)

    def test_rejects_empty_patch(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            validate_patch_text("  ")


if __name__ == "__main__":
    unittest.main()
