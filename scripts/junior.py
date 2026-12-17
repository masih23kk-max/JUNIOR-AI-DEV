#!/usr/bin/env python3
"""Single entry point for Junior AI Dev's lightweight project utilities."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from select_project import resolve_project


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("projects", help="List registered projects")
    sub.add_parser("doctor", help="Run local documentation, registry, and unit-test checks")
    sub.add_parser("validate-registry", help="Validate project registry metadata")
    show = sub.add_parser("show", help="Show registered metadata for one project")
    show.add_argument("project_id")
    inspect = sub.add_parser("inspect", help="Read-only overview of a registered GitHub repository")
    inspect.add_argument("project_id")
    args = parser.parse_args()

    if args.command == "doctor":
        checks = [
            ("documentation", [sys.executable, str(ROOT / "scripts" / "check_docs.py")]),
            ("project registry", [sys.executable, str(ROOT / "scripts" / "validate_registry.py")]),
            ("unit tests", [sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-v"]),
        ]
        failed = []
        for label, command in checks:
            print("\\n== {} ==".format(label))
            result = subprocess.run(command, check=False)
            if result.returncode:
                failed.append(label)
        if failed:
            print("\\nDoctor found failures: " + ", ".join(failed), file=sys.stderr)
            return 1
        print("\\nDoctor checks passed ({} checks).".format(len(checks)))
        return 0

    if args.command == "projects":
        registry = json.loads((ROOT / "config" / "projects.json").read_text(encoding="utf-8"))
        print("ID\tREPOSITORY\tVISIBILITY\tDEFAULT BRANCH")
        for project in registry.get("projects", []):
            print("{}\t{}\t{}\t{}".format(project["id"], project["repository"], project.get("visibility", "unknown"), project.get("default_branch", "unknown")))
        return 0

    if args.command == "validate-registry":
        tool = ROOT / "scripts" / "validate_registry.py"
        return subprocess.run([sys.executable, str(tool)], check=False).returncode

    try:
        project = resolve_project(args.project_id)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 1
    if args.command == "show":
        print(json.dumps(project, ensure_ascii=False, indent=2))
        print("Registry metadata only; this command does not access repository files.")
        return 0

    tool = ROOT / "scripts" / "inspect_remote_repo.py"
    result = subprocess.run([sys.executable, str(tool), project["repository"]], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
