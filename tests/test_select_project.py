import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from select_project import resolve_project


class ProjectRegistryTests(unittest.TestCase):
    def test_resolves_known_project(self):
        project = resolve_project("mlbb")
        self.assertEqual(project["repository"], "masih23kk-max/MLBB")

    def test_unknown_project_lists_options(self):
        with self.assertRaisesRegex(ValueError, "Available"):
            resolve_project("missing-project")

    def test_custom_registry(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "projects.json"
            path.write_text(json.dumps({"projects": [
                {"id": "sample", "repository": "owner/repo"}
            ]}), encoding="utf-8")
            self.assertEqual(resolve_project("sample", path)["repository"], "owner/repo")


if __name__ == "__main__":
    unittest.main()
