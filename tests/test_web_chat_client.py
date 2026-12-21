import unittest
from pathlib import Path


class WebChatClientTests(unittest.TestCase):
    def test_api_errors_are_added_to_chat_history(self):
        page = (Path(__file__).resolve().parents[1] / "web" / "index.html").read_text(encoding="utf-8")
        self.assertIn("const errorText='خطا: '+err.message;messages.push({role:'assistant',content:errorText});add('assistant',errorText);", page)
        self.assertNotIn("کلید API را در متغیر محیطی سرور تنظیم کن.", page)


if __name__ == "__main__":
    unittest.main()
