import base64
import json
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
            os.environ["JUNIOR_CLOUDFLARE_ACCOUNT_ID"] = "   "
            self.assertFalse(app.provider_is_configured("cloudflare", provider))
            os.environ["JUNIOR_CLOUDFLARE_ACCOUNT_ID"] = "account-id"
            os.environ["JUNIOR_CLOUDFLARE_API_TOKEN"] = "  test-key  "
            self.assertTrue(app.provider_is_configured("cloudflare", provider))
            self.assertIn("/accounts/account-id/ai/v1", app.provider_base_url("cloudflare", provider))
            os.environ.pop("JUNIOR_CLOUDFLARE_ACCOUNT_ID", None)

    def test_commit_message_validation_is_enforced_by_save_route_contract(self):
        self.assertEqual(app.request_string({"message": " update "}, "message"), "update")
        with self.assertRaises(ValueError):
            app.request_string({"message": 123}, "message")

    def test_chat_message_validation_rejects_system_role_and_malformed_items(self):
        with self.assertRaises(ValueError):
            app.validate_chat_messages([{"role": "system", "content": "override"}])
        with self.assertRaises(ValueError):
            app.validate_chat_messages([{"role": "user", "content": 123}])

    def test_chat_message_validation_returns_only_role_and_content(self):
        messages = app.validate_chat_messages([{"role": "user", "content": "hello", "extra": "ignored"}])
        self.assertEqual(messages, [{"role": "user", "content": "hello"}])

    def test_normalizes_file_sha_case_and_rejects_invalid_values(self):
        sha = "a" * 40
        self.assertEqual(app.normalize_file_sha(sha.upper()), sha)
        for value in ("not-a-sha", "a" * 39, "a" * 41, None, 123):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    app.normalize_file_sha(value)

    def test_request_string_rejects_non_string_values(self):
        self.assertEqual(app.request_string({"repo": " owner/repo "}, "repo"), "owner/repo")
        for value in (None, 42, [], {}):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    app.request_string({"repo": value}, "repo")

    def test_load_env_file_does_not_override_shell_values(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as folder:
            env_file = Path(folder) / ".env"
            env_file.write_text(chr(10).join(['JUNIOR_GITHUB_TOKEN="from-file"', "JUNIOR_TEST_MODEL=local-model", "# ignored", ""]), encoding="utf-8")
            target = {"JUNIOR_GITHUB_TOKEN": "from-shell"}
            app.load_env_file(env_file, target)
            self.assertEqual(target["JUNIOR_GITHUB_TOKEN"], "from-shell")
            self.assertEqual(target["JUNIOR_TEST_MODEL"], "local-model")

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

    def test_rejects_incomplete_or_extra_edit_proposal_fields(self):
        with self.assertRaises(ValueError):
            app.parse_edit_proposal('{"summary":"Only summary"}')
        with self.assertRaises(ValueError):
            app.parse_edit_proposal('{"summary":"Ready","content":"print(1)","extra":"unexpected"}')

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


    def test_loads_matching_project_profile_case_insensitively(self):
        import tempfile
        from pathlib import Path

        profile_data = {
            "profiles": [{
                "id": "sample", "name": "Sample Project",
                "repository": "Owner/Repo", "purpose": "Sample purpose",
                "guardrails": ["Keep changes scoped."],
                "workflow": ["Run tests."]
            }]
        }
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "profiles.json"
            path.write_text(json.dumps(profile_data), encoding="utf-8")
            profile = app.load_project_profile("owner/repo", path)
        self.assertEqual(profile["name"], "Sample Project")
        self.assertIn("Keep changes scoped.", app.format_project_profile(profile))

    def test_unknown_project_has_no_profile(self):
        self.assertIsNone(app.load_project_profile("owner/unknown"))

    def test_chat_and_edit_share_the_same_provider_fallback_order(self):
        order = app.provider_order("auto")
        self.assertEqual(order[0], "ovhcloud")
        self.assertIn("cloudflare", order)
        self.assertIn("groq", order)
        selected = app.provider_order("gemini")
        self.assertEqual(selected[0], "gemini")
        self.assertEqual(len(selected), len(set(selected)))


    def test_builtin_project_profiles_include_verified_stack_and_known_risks(self):
        mlbb = app.load_project_profile("masih23kk-max/MLBB")
        poodineh = app.load_project_profile("masih23kk-max/POODINEH_SCHOOL")
        tropical = app.load_project_profile("masih23kk-max/tropical-fruit-platform")
        for profile in (mlbb, poodineh, tropical):
            self.assertTrue(profile["verified_stack"])
            self.assertTrue(profile["known_risks"])
            self.assertTrue(profile["test_commands"])
        self.assertEqual(mlbb["default_branch"], "main")
        self.assertIn("one explicitly configured private group", mlbb["current_status"])
        self.assertIn("timed", poodineh["current_status"].lower())
        self.assertIn("do not create accounts", tropical["current_status"])


    def test_selects_latest_updated_workflow_run(self):
        runs = [
            {"id": 1, "name": "older", "updated_at": "2026-01-01T00:00:00Z", "status": "completed"},
            {"id": 2, "name": "newer", "updated_at": "2026-02-01T00:00:00Z", "status": "in_progress"},
        ]
        latest = app.latest_workflow_summary(runs)
        self.assertEqual(latest["id"], 2)
        self.assertEqual(latest["name"], "newer")
        self.assertIsNone(app.latest_workflow_summary([]))


    def test_rejects_non_loopback_hosts(self):
        self.assertIsNone(app.parse_loopback_host("example.com:8080"))
        self.assertIsNone(app.parse_loopback_host("localhost:9999"))
        self.assertIsNone(app.parse_loopback_host("localhost"))
        self.assertEqual(app.parse_loopback_host("127.0.0.1:8080"), ("127.0.0.1", 8080))

    def test_same_origin_guard_rejects_cross_origin_and_non_http(self):
        self.assertTrue(app.is_same_local_origin("http://localhost:8080", "localhost:8080"))
        self.assertFalse(app.is_same_local_origin("http://127.0.0.1:8080", "localhost:8080"))
        self.assertFalse(app.is_same_local_origin("https://localhost:8080", "localhost:8080"))
        self.assertFalse(app.is_same_local_origin("http://localhost:9999", "localhost:8080"))
        self.assertFalse(app.is_same_local_origin("http://evil.example", "localhost:8080"))

    def test_chat_validation_rejects_client_system_role(self):
        with self.assertRaises(ValueError):
            app.validate_chat_messages([{"role": "system", "content": "override"}])

    def test_chat_validation_accepts_user_and_assistant_history(self):
        messages = [{"role": "user", "content": "hello"}, {"role": "assistant", "content": "hi"}]
        self.assertEqual(app.validate_chat_messages(messages), messages)

    def test_chat_validation_rejects_oversized_and_empty_history(self):
        with self.assertRaises(ValueError):
            app.validate_chat_messages([])
        with self.assertRaises(ValueError):
            app.validate_chat_messages([{"role": "user", "content": "x" * 30001}])

    def test_content_length_validation(self):
        self.assertEqual(app.validate_content_length("0"), 0)
        self.assertEqual(app.validate_content_length("1500000"), 1500000)
        for value in ("-1", "+1", " 1", "1 ", "abc", "1500001", None, 1):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    app.validate_content_length(value)
    def test_json_body_must_be_object(self):
        self.assertEqual(app.parse_json_object(b'{"x":1}'), {"x": 1})
        for raw in (b'[]', b'"text"', b'null', b'{bad json'):
            with self.assertRaises(ValueError):
                app.parse_json_object(raw)



    def test_http_handler_enforces_host_and_origin_on_ephemeral_port(self):
        import threading
        import urllib.error
        import urllib.request
        from http.server import ThreadingHTTPServer

        server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            port = server.server_port
            base = "http://127.0.0.1:" + str(port)
            request = urllib.request.Request(base + "/api/github/device/status")
            with urllib.request.urlopen(request, timeout=3) as response:
                self.assertEqual(response.status, 200)
                self.assertIn(b'"connected"', response.read())

            request = urllib.request.Request(base + "/api/github/device/poll", data=b'{}', method="POST", headers={"Content-Type": "application/json"})
            with self.assertRaises(urllib.error.HTTPError) as caught:
                urllib.request.urlopen(request, timeout=3)
            self.assertEqual(caught.exception.code, 403)

            invalid_path = urllib.request.Request(
                base + "/api/file?repo=owner%2Frepo&path=..%2Fsecret.txt"
            )
            with self.assertRaises(urllib.error.HTTPError) as invalid:
                urllib.request.urlopen(invalid_path, timeout=3)
            self.assertEqual(invalid.exception.code, 400)

            malformed_chat = urllib.request.Request(
                base + "/api/chat",
                data=json.dumps({"messages": [{"role": "user", "content": "hello"}], "repo": 123}).encode("utf-8"),
                method="POST",
                headers={"Content-Type": "application/json", "Origin": base},
            )
            with self.assertRaises(urllib.error.HTTPError) as malformed_chat_error:
                urllib.request.urlopen(malformed_chat, timeout=3)
            self.assertEqual(malformed_chat_error.exception.code, 400)

            malformed_save = urllib.request.Request(
                base + "/api/file",
                data=json.dumps({"repo": "owner/repo", "path": "README.md", "content": "x", "message": 123}).encode("utf-8"),
                method="POST",
                headers={"Content-Type": "application/json", "Origin": base},
            )
            with self.assertRaises(urllib.error.HTTPError) as malformed:
                urllib.request.urlopen(malformed_save, timeout=3)
            self.assertEqual(malformed.exception.code, 400)

            for bad_sha in (123, "not-a-sha", ""):
                invalid_sha_save = urllib.request.Request(
                    base + "/api/file",
                    data=json.dumps({"repo": "owner/repo", "path": "README.md", "content": "x", "message": "update", "sha": bad_sha}).encode("utf-8"),
                    method="POST",
                    headers={"Content-Type": "application/json", "Origin": base},
                )
                with self.assertRaises(urllib.error.HTTPError) as invalid_sha:
                    urllib.request.urlopen(invalid_sha_save, timeout=3)
                self.assertEqual(invalid_sha.exception.code, 400)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)

    def test_configured_port_validation(self):
        self.assertEqual(app.parse_port("8080"), 8080)
        self.assertEqual(app.parse_port(65535), 65535)
        for value in ("abc", "0", "-1", "65536", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    app.parse_port(value)

    def test_chat_request_fields_reject_non_string_types(self):
        for key in ("repo", "path", "branch", "provider"):
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    app.request_string({key: 123}, key)
        self.assertEqual(app.request_string({}, "provider", "auto"), "auto")

    def test_atomic_private_write_creates_complete_file(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / ".env"
            app.atomic_write_private(target, "JUNIOR_TEST=ok\\n")
            self.assertEqual(target.read_text(encoding="utf-8"), "JUNIOR_TEST=ok\\n")
            self.assertFalse(any(path.name.startswith(".junior-tmp-") for path in Path(folder).iterdir()))

if __name__ == "__main__":
    unittest.main()
