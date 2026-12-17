# Quick Start

Junior AI Dev is a free-first toolkit for organizing and inspecting software projects. The scripts are read-only unless a command explicitly says otherwise.

## Requirements
- Python 3.8 or newer
- No third-party Python packages

## Inspect a project
From the repository root:

```bash
python scripts/inspect_project.py ../YOUR_PROJECT
```

Save the JSON report:

```bash
python scripts/inspect_project.py ../YOUR_PROJECT --output inspection.json
```

The inspector reports file and directory counts, likely technology stack, top-level entries, and up to 100 sample files. It skips common generated/dependency directories.

## Validate a task request
Create a Markdown task file using `docs/TASK_TEMPLATE.md`, fill in all required fields, then run:

```bash
python scripts/validate_task.py task.md
```

Exit codes:
- `0`: request looks complete
- `1`: required information is missing
- `2`: the file could not be read

## Tests

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs documentation checks and unit tests on pushes and pull requests to `main`.

## Submit a task from GitHub Issues

1. Open the repository's Issues tab and choose **Junior task intake**.
2. Fill the fields, including at least one acceptance criterion.
3. Submit the issue. The `junior-task` label starts the intake workflow.
4. Open Actions and select the completed **Junior task intake** run.
5. Download the `junior-task-intake-report` artifact (available for 7 days).

This automation validates the task request and creates a read-only repository inspection report. It does **not** autonomously modify source code or deploy anything.

## Prepare a safe local change branch

In a local clone, after ensuring the repository has no uncommitted changes:

```bash
python scripts/prepare_change_branch.py ../YOUR_PROJECT "Describe the task"
```

The helper refuses a dirty working tree, a non-Git directory, or an existing branch name. It creates a local branch such as `junior/add-login-screen`. It does not edit files, push, merge, or deploy. This is a preparatory step; code changes and review are separate.

## Select a registered project

The verified repository list is stored in `config/projects.json`. Resolve a project ID:

```bash
python scripts/select_project.py mlbb
python scripts/select_project.py poodineh-school
```

This lookup confirms the registry entry only; it does not fetch files from the target repository. Private-repository automation requires an authorized GitHub connection or separately configured credentials. Never paste access tokens into task issues or chat.

## Inspect a GitHub repository remotely (read-only)

Install and sign in to GitHub CLI (`gh`) on your computer or Codespace, using its normal browser-based authentication. Do not paste access tokens into ChatGPT, task issues, or source files.

Then run:

```bash
gh auth status
python scripts/inspect_remote_repo.py masih23kk-max/MLBB
python scripts/inspect_remote_repo.py masih23kk-max/POODINEH_SCHOOL
```

The report includes repository visibility, default branch, description, file count, top-level paths, and file-extension counts. It only reads GitHub metadata and the repository tree; it does not download file contents, modify code, push, or deploy. Access to private repositories depends on the signed-in GitHub account's permissions. GitHub may truncate very large recursive tree responses; the report exposes this in `tree_truncated`.

## One command entry point

List projects:

```bash
python scripts/junior.py projects
```

Inspect a registered project by its ID:

```bash
python scripts/junior.py inspect mlbb
python scripts/junior.py inspect poodineh-school
```

This combines registry selection with the read-only remote overview. It requires GitHub CLI to be installed and authenticated for repository access.

## Apply a reviewed patch locally

Save a proposed unified diff as a `change.patch` file outside the target project's working tree. Make sure the target clone is clean, then run:

```bash
python scripts/apply_patch_local.py ../YOUR_PROJECT ../change.patch "Describe the task"
```

The helper checks the patch format and paths (including blocking absolute paths and parent-directory traversal), verifies that Git can apply it, creates a fresh `junior/<task-slug>` branch, applies the patch, and runs `git diff --check`. Inspect the result with `git diff`. It does not push, merge, or deploy. This helper expects a unified text diff and does not support binary patches.
