#!/usr/bin/env python3
"""Validate the project registry using Python's standard library."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "config" / "projects.json"
PROJECT_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ["registry root must be a JSON object"]
    if data.get("schema_version") != 1:
        errors.append("schema_version must equal 1")
    projects = data.get("projects")
    if not isinstance(projects, list):
        return errors + ["projects must be a list"]
    seen_ids = set()
    seen_repositories = set()
    for index, project in enumerate(projects):
        prefix = "projects[{}]".format(index)
        if not isinstance(project, dict):
            errors.append(prefix + " must be an object")
            continue
        project_id = project.get("id")
        repository = project.get("repository")
        visibility = project.get("visibility")
        branch = project.get("default_branch")
        if not isinstance(project_id, str) or not PROJECT_ID.fullmatch(project_id):
            errors.append(prefix + ".id must be lowercase kebab-case")
        elif project_id in seen_ids:
            errors.append(prefix + ".id is duplicated: " + project_id)
        else:
            seen_ids.add(project_id)
        if not isinstance(repository, str) or not REPOSITORY.fullmatch(repository):
            errors.append(prefix + ".repository must be owner/name")
        elif repository.lower() in seen_repositories:
            errors.append(prefix + ".repository is duplicated: " + repository)
        else:
            seen_repositories.add(repository.lower())
        if visibility not in ("public", "private", "internal"):
            errors.append(prefix + ".visibility must be public, private, or internal")
        if not isinstance(branch, str) or not branch.strip():
            errors.append(prefix + ".default_branch must be a non-empty string")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=REGISTRY)
    args = parser.parse_args()
    try:
        data = json.loads(args.registry.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print("ERROR: {}".format(exc))
        return 2
    errors = validate(data)
    if errors:
        for error in errors:
            print("ERROR: " + error)
        return 1
    print("Project registry valid ({} projects).".format(len(data["projects"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
