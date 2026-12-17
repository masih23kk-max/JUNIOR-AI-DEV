#!/usr/bin/env python3
"""Safely create a local Git branch for a focused code change; never pushes or deploys."""
import argparse
import re
import subprocess
import sys
from pathlib import Path


def run_git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root)] + list(args),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Git command failed")
    return result.stdout.strip()


def normalize_branch_name(task: str, prefix: str = "junior") -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", task.lower()).strip("-")
    if not slug:
        raise ValueError("Task name must contain letters or numbers")
    return (prefix + "/" + slug)[:240].rstrip("-")


def prepare_branch(root: Path, task: str, prefix: str = "junior") -> str:
    root = root.resolve()
    if not (root / ".git").exists():
        # Supports linked worktrees where .git is a file.
        if not (root / ".git").is_file():
            raise RuntimeError("The selected directory is not a Git repository")
    status = run_git(root, "status", "--porcelain")
    if status:
        raise RuntimeError("Working tree is not clean; commit or stash changes first")
    current = run_git(root, "branch", "--show-current")
    if not current:
        raise RuntimeError("Detached HEAD; switch to a named branch first")
    branch = normalize_branch_name(task, prefix)
    existing = run_git(root, "branch", "--list", branch)
    if existing:
        raise RuntimeError("Branch already exists: " + branch)
    run_git(root, "switch", "-c", branch)
    return branch


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_path", type=Path)
    parser.add_argument("task", help="Short task description used to name the branch")
    parser.add_argument("--prefix", default="junior")
    args = parser.parse_args()
    try:
        branch = prepare_branch(args.project_path, args.task, args.prefix)
    except (RuntimeError, ValueError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 1
    print("Created local branch: " + branch)
    print("No files were changed, pushed, or deployed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
