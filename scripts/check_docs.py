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
]

def main():
    missing = [item for item in REQUIRED if not (ROOT / item).is_file()]
    if missing:
        print("Missing required documentation files:")
        for item in missing:
            print(f" - {item}")
        return 1
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    registry = (ROOT / "docs/PROJECTS.md").read_text(encoding="utf-8")
    if "multi-project" not in readme.lower():
        print("README should describe the multi-project purpose.")
        return 1
    if "Project Registry" not in readme:
        print("README should link/mention the Project Registry.")
        return 1
    if "| Project | Repository | Known focus |" not in registry:
        print("Project registry table header is missing or malformed.")
        return 1
    print(f"Documentation checks passed ({len(REQUIRED)} required files).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
