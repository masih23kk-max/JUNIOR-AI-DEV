#!/usr/bin/env python3
"""Read-only remote repository overview using GitHub CLI authentication (gh auth)."""
import argparse
import json
import subprocess
import sys


def gh_api(endpoint: str) -> dict:
    result = subprocess.run(
        ["gh", "api", endpoint],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
    )
    if result.returncode:
        message = result.stderr.strip()
        if "gh: command not found" in message.lower():
            message = "GitHub CLI (gh) is not installed."
        raise RuntimeError(message or "GitHub CLI request failed")
    return json.loads(result.stdout)


def inspect_remote(repository: str) -> dict:
    repo = gh_api("repos/" + repository)
    branch = repo.get("default_branch", "main")
    tree = gh_api("repos/" + repository + "/git/trees/" + branch + "?recursive=1")
    entries = tree.get("tree", [])
    files = [entry["path"] for entry in entries if entry.get("type") == "blob"]
    extensions = {}
    for path in files:
        if "." in path.rsplit("/", 1)[-1]:
            ext = path.rsplit(".", 1)[-1].lower()
            extensions[ext] = extensions.get(ext, 0) + 1
    return {
        "repository": repo.get("full_name", repository),
        "visibility": "private" if repo.get("private") else "public",
        "default_branch": branch,
        "description": repo.get("description"),
        "file_count": len(files),
        "top_level_entries": sorted({path.split("/", 1)[0] for path in files})[:100],
        "extensions": dict(sorted(extensions.items(), key=lambda item: (-item[1], item[0]))),
        "tree_truncated": tree.get("truncated", False),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", help="owner/repo, for example masih23kk-max/MLBB")
    args = parser.parse_args()
    try:
        report = inspect_remote(args.repository)
    except (RuntimeError, json.JSONDecodeError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print("Read-only overview; no files or repository settings were changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
