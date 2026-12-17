#!/usr/bin/env python3
"""Apply a reviewed unified diff on a fresh local branch; never pushes or deploys."""
import argparse
import re
import subprocess
import sys
from pathlib import Path

from prepare_change_branch import prepare_branch


def validate_patch_text(patch_text: str) -> None:
    if not patch_text.strip():
        raise ValueError("Patch file is empty")
    if "GIT binary patch" in patch_text or "Binary files " in patch_text:
        raise ValueError("Binary patches are not supported")
    paths = []
    for line in patch_text.splitlines():
        if line.startswith("diff --git "):
            match = re.match(r"diff --git a/(.+) b/(.+)$", line)
            if not match:
                raise ValueError("Malformed diff header")
            paths.extend(match.groups())
    if not paths:
        raise ValueError("No Git diff file headers found")
    for path in paths:
        normalized = path.replace("\\", "/")
        if normalized.startswith("/") or re.match(r"^[A-Za-z]:", normalized):
            raise ValueError("Absolute paths are not allowed in patches")
        if any(part == ".." for part in normalized.split("/")):
            raise ValueError("Parent-directory traversal is not allowed in patches")
        if normalized == ".":
            raise ValueError("Invalid patch path")


def run_git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root)] + list(args),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Git command failed")
    return result.stdout.strip()


def apply_patch(root: Path, patch_file: Path, task: str) -> str:
    root = root.resolve()
    patch_file = patch_file.resolve()
    patch_text = patch_file.read_text(encoding="utf-8")
    validate_patch_text(patch_text)
    # Check patch applicability before creating a branch.
    result = subprocess.run(
        ["git", "-C", str(root), "apply", "--check", str(patch_file)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Patch does not apply cleanly")
    branch = prepare_branch(root, task)
    result = subprocess.run(
        ["git", "-C", str(root), "apply", str(patch_file)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
    )
    if result.returncode:
        raise RuntimeError("Patch application failed on branch " + branch + ": " +
                           (result.stderr.strip() or "Git apply failed"))
    try:
        run_git(root, "diff", "--check")
    except RuntimeError as exc:
        # Revert only the patch's tracked worktree changes, not unrelated content.
        subprocess.run(["git", "-C", str(root), "apply", "--reverse", str(patch_file)],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        raise RuntimeError("Patch failed whitespace validation and was reverted: " + str(exc))
    return branch


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_path", type=Path)
    parser.add_argument("patch_file", type=Path, help="Reviewed unified diff file")
    parser.add_argument("task", help="Short task description for the branch name")
    args = parser.parse_args()
    try:
        branch = apply_patch(args.project_path, args.patch_file, args.task)
    except (OSError, RuntimeError, ValueError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 1
    print("Applied patch on local branch: " + branch)
    print("Review with: git diff --stat && git diff")
    print("No push, merge, or deployment was performed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
