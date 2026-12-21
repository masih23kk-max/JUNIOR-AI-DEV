#!/usr/bin/env python3
"""Extract the inline browser script and validate its JavaScript syntax with Node.js."""
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


class InlineScriptParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_script = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "script":
            self.in_script = True

    def handle_endtag(self, tag):
        if tag.lower() == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.in_script:
            self.parts.append(data)


def main():
    node = shutil.which("node")
    if not node:
        print("Node.js is required for the browser JavaScript syntax check.", file=sys.stderr)
        return 2

    html_path = Path(__file__).resolve().parents[1] / "web" / "index.html"
    parser = InlineScriptParser()
    parser.feed(html_path.read_text(encoding="utf-8"))
    script = "\n".join(parser.parts).strip()
    if not script:
        print("No inline JavaScript found in web/index.html.", file=sys.stderr)
        return 1

    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
        handle.write(script)
        temp_path = Path(handle.name)
    try:
        result = subprocess.run([node, "--check", str(temp_path)], text=True, capture_output=True)
        if result.returncode:
            print(result.stdout, end="")
            print(result.stderr, end="", file=sys.stderr)
            return result.returncode
    finally:
        temp_path.unlink(missing_ok=True)

    print("Browser JavaScript syntax check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
