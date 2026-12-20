#!/usr/bin/env python3
"""Validate a Junior AI Dev task request using only the Python standard library."""

from pathlib import Path
import argparse
import re
import sys

REQUIRED_FIELDS = (
    "Project/repository",
    "Task type",
    "Goal",
    "Desired behavior",
    "Constraints",
    "Acceptance criteria",
    "Permission",
)


def validate(text: str) -> list[str]:
    missing = []
    for field in REQUIRED_FIELDS:
        # Use horizontal whitespace only: \s can cross lines and falsely
        # treat the next field as the value of an empty field.
        pattern = rf"(?im)^[ \t]*-[ \t]*\*\*{re.escape(field)}:\*\*[ \t]*(.*?)[ \t]*$"
        match = re.search(pattern, text)
        has_value = bool(match and match.group(1).strip())
        if field == "Acceptance criteria" and match and not has_value:
            # This template stores criteria as non-empty checkboxes on following lines.
            section = text[match.end():]
            next_field = re.search(r"(?m)^[ \\t]*-[ \\t]*\\*\\*", section)
            if next_field:
                section = section[:next_field.start()]
            has_value = bool(re.search(r"(?m)^[ \\t]+-[ \\t]*\\[[ xX]\\][ \\t]*\\S", section))
        if not has_value:
            missing.append(field)
    if not re.search(r"(?m)^[ \t]*-[ \t]*\[[ \t]*\][ \t]*\S", text):
        missing.append("At least one acceptance-criteria checkbox")
    return missing


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request_file", type=Path, help="Markdown task request to validate")
    args = parser.parse_args()
    try:
        text = args.request_file.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: cannot read {args.request_file}: {exc}", file=sys.stderr)
        return 2

    missing = validate(text)
    if missing:
        print("Task request is incomplete. Fill in:")
        for field in missing:
            print(f" - {field}")
        return 1
    print("Task request looks complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
