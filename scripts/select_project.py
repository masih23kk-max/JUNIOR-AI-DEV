#!/usr/bin/env python3
"""Resolve a project identifier from the repository registry without accessing its code."""
import argparse
import json
from pathlib import Path


DEFAULT_REGISTRY = Path(__file__).resolve().parents[1] / "config" / "projects.json"


def resolve_project(project_id: str, registry_path: Path = DEFAULT_REGISTRY) -> dict:
    data = json.loads(registry_path.read_text(encoding="utf-8"))
    for project in data.get("projects", []):
        if project.get("id") == project_id:
            return project
    available = ", ".join(sorted(p.get("id", "") for p in data.get("projects", [])))
    raise ValueError("Unknown project id {!r}. Available: {}".format(project_id, available))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_id")
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    args = parser.parse_args()
    project = resolve_project(args.project_id, args.registry)
    print(json.dumps(project, ensure_ascii=False, indent=2))
    print("Registry lookup only; no repository files were fetched or changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
