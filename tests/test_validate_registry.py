import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_registry import validate


VALID = {
    "schema_version": 1,
    "projects": [
        {"id": "demo-app", "repository": "owner/repo", "visibility": "public", "default_branch": "main"}
    ],
}


class ValidateRegistryTests(unittest.TestCase):
    def test_valid_registry(self):
        self.assertEqual(validate(VALID), [])

    def test_duplicate_ids_and_repositories_are_rejected(self):
        data = dict(VALID)
        data["projects"] = VALID["projects"] * 2
        errors = validate(data)
        self.assertTrue(any("id is duplicated" in error for error in errors))
        self.assertTrue(any("repository is duplicated" in error for error in errors))

    def test_invalid_fields_are_rejected(self):
        project = dict(VALID["projects"][0], id="Bad ID", repository="not-a-repo", visibility="unknown", default_branch=" ")
        errors = validate({"schema_version": 2, "projects": [project]})
        self.assertGreaterEqual(len(errors), 5)

    def test_projects_must_be_a_list(self):
        self.assertIn("projects must be a list", validate({"schema_version": 1, "projects": {}}))

    def test_non_object_root_is_rejected(self):
        self.assertEqual(validate([]), ["registry root must be a JSON object"])


if __name__ == "__main__":
    unittest.main()
