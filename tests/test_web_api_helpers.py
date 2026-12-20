import base64
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app


class WebApiHelperTests(unittest.TestCase):
    @patch("app.github_request")
    def test_lists_directory_entries_with_branch(self, request):
        request.return_value = [
            {"name": "main.py", "path": "src/main.py", "type": "file", "size": 20},
            {"name": "lib", "path": "src/lib", "type": "dir", "size": 0},
        ]
        entries = app.github_directory_entries("owner/repo", "src", ref="dev")
        self.assertEqual(entries[0]["type"], "dir")
        self.assertEqual(entries[1]["name"], "main.py")
        request.assert_called_once_with("/repos/owner/repo/contents/src?ref=dev")

    def test_rejects_directory_traversal(self):
        with self.assertRaises(ValueError):
            app.github_directory_entries("owner/repo", "../private")

    def test_ovhcloud_is_configured_without_api_key(self):
        provider = app.PROVIDERS["ovhcloud"]
        self.assertTrue(app.provider_is_configured("ovhcloud", provider))
        self.assertEqual(app.provider_headers(provider, {}), {"Content-Type": "application/json"})

    def test_cloudflare_requires_account_and_key(self):
        from unittest.mock import patch
        provider = app.PROVIDERS["cloudflare"]
        with patch.dict("os.environ", {"JUNIOR_CLOUDFLARE_API_TOKEN": "test-key"}, clear=False):
            import os
            os.environ.pop("JUNIOR_CLOUDFLARE_ACCOUNT_ID", None)
            self.assertFalse(app.provider_is_configured("cloudflare", provider))
            os.environ["JUNIOR_CLOUDFLARE_ACCOUNT_ID"] = "account-id"
            self.assertTrue(app.provider_is_configured("cloudflare", provider))
            self.assertIn("/accounts/account-id/ai/v1", app.provider_base_url("cloudflare", provider))
            os.environ.pop("JUNIOR_CLOUDFLARE_ACCOUNT_ID", None)

    def test_load_env_file_does_not_override_shell_values(self):
        import os
        import tempfile
        from pathlib import Path
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as folder:
            env_file = Path(folder) / ".env"
            env_file.write_text(chr(10).join(['JUNIOR_GITHUB_TOKEN="from-file"', "JUNIOR_TEST_MODEL=local-model", "# ignored", ""]), encoding="utf-8")
            with patch.dict(os.environ, {"JUNIOR_GITHUB_TOKEN": "from-shell"}, clear=False):
                os.environ.pop("JUNIOR_TEST_MODEL", None)
                app.load_env_file(env_file)
                self.assertEqual(os.environ["JUNIOR_GITHUB_TOKEN"], "from-shell")
                self.assertEqual(os.environ["JUNIOR_TEST_MODEL"], "local-model")
                os.environ.pop("JUNIOR_TEST_MODEL", None)

    def test_builds_unified_edit_diff(self):
        diff = app.build_edit_diff("old value" + chr(10), "new value" + chr(10), "sample.py")
        self.assertIn("--- sample.py", diff)
        self.assertIn("+++ sample.py (Junior draft)", diff)
        self.assertIn("-old value", diff)
        self.assertIn("+new value", diff)

    def test_parses_plain_and_fenced_edit_json(self):
        summary, content = app.parse_edit_proposal('{"summary":"Fixed bug","content":"print(1)"}')
        self.assertEqual(summary, "Fixed bug")
        self.assertEqual(content, "print(1)")
        fenced = '```json\n{"summary":"Added test","content":"assert True"}\n```'
        self.assertEqual(app.parse_edit_proposal(fenced), ("Added test", "assert True"))

    def test_rejects_incomplete_edit_proposal(self):
        with self.assertRaises(ValueError):
            app.parse_edit_proposal('{"summary":"Only summary"}')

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
