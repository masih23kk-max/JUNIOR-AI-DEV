import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from inspect_remote_repo import inspect_remote


class RemoteInspectionTests(unittest.TestCase):
    @patch("inspect_remote_repo.subprocess.run")
    def test_summarizes_remote_tree(self, mocked_run):
        def fake_run(command, **kwargs):
            endpoint = command[-1]
            if endpoint == "repos/owner/repo":
                payload = {"full_name": "owner/repo", "private": True,
                           "default_branch": "main", "description": "Demo"}
            else:
                payload = {"tree": [
                    {"path": "app.py", "type": "blob"},
                    {"path": "README.md", "type": "blob"},
                    {"path": "src", "type": "tree"},
                    {"path": "src/main.py", "type": "blob"}
                ], "truncated": False}
            return subprocess.CompletedProcess(command, 0, json.dumps(payload), "")
        mocked_run.side_effect = fake_run
        result = inspect_remote("owner/repo")
        self.assertEqual(result["file_count"], 3)
        self.assertEqual(result["visibility"], "private")
        self.assertEqual(result["extensions"]["py"], 2)

    @patch("inspect_remote_repo.subprocess.run")
    def test_reports_auth_error(self, mocked_run):
        mocked_run.return_value = subprocess.CompletedProcess(
            ["gh", "api"], 1, "", "not authenticated"
        )
        with self.assertRaisesRegex(RuntimeError, "not authenticated"):
            inspect_remote("owner/repo")


if __name__ == "__main__":
    unittest.main()
