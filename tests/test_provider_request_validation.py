import unittest
from pathlib import Path


class ProviderRequestValidationTests(unittest.TestCase):
    def test_chat_and_edit_provider_fields_use_string_validation(self):
        source = (Path(__file__).resolve().parents[1] / "app.py").read_text(encoding="utf-8")
        self.assertEqual(source.count('preferred=request_string(data, "provider", "auto") or "auto"'), 2)
        self.assertNotIn('preferred=data.get("provider","auto")', source)


if __name__ == "__main__":
    unittest.main()
