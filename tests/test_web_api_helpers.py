import base64
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app


class WebApiHelperTests(unittest.TestCase):
    def test_rejects_invalid_repository_and_traversal(self):
        with self.assertRaises(ValueError):
            app.validate_repo_path("owner/repo/extra", "README.md")
        with self.assertRaises(ValueError):
            app.validate_repo_path("owner/repo", "../secrets.txt")

    @patch("app.github_request")
    def test_reads_file_from_selected_branch(self, request):
        request.return_value = {
            "type": "file",
            "content": base64.b64encode(b"print('hello')").decode("ascii"),
            "sha": "blob-sha",
        }
        content, sha = app.github_file_text("owner/repo", "src/main.py", ref="feature/test")
        self.assertEqual(content, "print('hello')")
        self.assertEqual(sha, "blob-sha")
        request.assert_called_once_with(
            "/repos/owner/repo/contents/src/main.py?ref=feature%2Ftest"
        )

    @patch("app.github_request")
    def test_enforces_context_size_limit(self, request):
        request.return_value = {
            "type": "file",
            "content": base64.b64encode(b"0123456789").decode("ascii"),
            "sha": "blob-sha",
        }
        with self.assertRaises(ValueError):
            app.github_file_text("owner/repo", "large.txt", max_chars=5)


if __name__ == "__main__":
    unittest.main()
