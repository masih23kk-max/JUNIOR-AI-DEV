#!/usr/bin/env python3
"""Lightweight consistency checks for JUNIOR-AI-DEV documentation."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md",
    "docs/ROADMAP.md",
    "docs/PROJECTS.md",
    "docs/WORKFLOW.md",
    "docs/ASSISTANT_GUIDE.md",
    "docs/TASK_TEMPLATE.md",
    "docs/PROJECT_INSPECTION_CHECKLIST.md",
    "docs/REQUEST_INTAKE.md",
    "docs/CHANGE_REPORT_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/bug_report.md",
    ".github/ISSUE_TEMPLATE/feature_request.md",
]


def main():
    missing = [item for item in REQUIRED if not (ROOT / item).is_file()]
    if missing:
        print("Missing required project files:")
        for item in missing:
            print(f" - {item}")
        return 1

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    registry = (ROOT / "docs/PROJECTS.md").read_text(encoding="utf-8")
    intake = (ROOT / "docs/REQUEST_INTAKE.md").read_text(encoding="utf-8")
    report = (ROOT / "docs/CHANGE_REPORT_TEMPLATE.md").read_text(encoding="utf-8")

    checks = [
        ("README should describe the multi-project purpose.", "multi-project" in readme.lower()),
        ("README should mention the Project Registry.", "Project Registry" in readme),
        ("Project registry table header is missing or malformed.", "| Project | Repository | Known focus |" in registry),
        ("Task intake must request a repository.", "**Repository:**" in intake),
        ("Verification report must include a verification section.", "## Verification" in report),
    ]
    failed = [message for message, passed in checks if not passed]
    if failed:
        print("Documentation consistency checks failed:")
        for message in failed:
            print(f" - {message}")
        return 1

    print(f"Documentation checks passed ({len(REQUIRED)} required files, {len(checks)} consistency rules).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
