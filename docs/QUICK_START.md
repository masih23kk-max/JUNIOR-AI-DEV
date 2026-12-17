# Quick Start

Junior AI Dev is a free-first toolkit for organizing and inspecting software projects. The scripts are read-only unless a command explicitly says otherwise.

## Requirements
- Python 3.8 or newer
- No third-party Python packages

## Inspect a project locally
From the repository root:

```bash
python scripts/inspect_project.py ../YOUR_PROJECT
python scripts/inspect_project.py ../YOUR_PROJECT --output inspection.json
```

The inspector reports file and directory counts, likely technology stack, top-level entries, and up to 100 sample files. It skips common generated/dependency directories.

## Validate a task request
Create a Markdown task file using `docs/TASK_TEMPLATE.md`, fill in all required fields, then run:

```bash
python scripts/validate_task.py task.md
```

Exit codes: `0` request looks complete, `1` required information is missing, `2` file could not be read.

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

The helper refuses a dirty working tree, a non-Git directory, or an existing branch name. It creates a local branch such as `junior/add-login-screen`. It does not edit files, push, merge, or deploy.

## Project registry and unified CLI

Registered projects are managed in `config/projects.json`. Use these commands:

```bash
python scripts/junior.py doctor                  # run docs, registry, and test checks\npython scripts/junior.py projects                 # list project IDs and repo metadata
python scripts/junior.py validate-registry        # check registry structure and entries
python scripts/junior.py show mlbb                # print metadata for one project
python scripts/junior.py show poodineh-school
python scripts/junior.py inspect mlbb             # read-only remote repository overview
```

`show` and `select_project.py` resolve registry metadata only; they do not fetch repository files. `inspect` calls the remote inspection helper and requires GitHub CLI (`gh`) installed and authenticated.

## Inspect a GitHub repository remotely (read-only)

Sign in to GitHub CLI using its normal browser-based authentication. Do not paste access tokens into ChatGPT, task issues, or source files.

```bash
gh auth status
python scripts/inspect_remote_repo.py masih23kk-max/MLBB
python scripts/inspect_remote_repo.py masih23kk-max/POODINEH_SCHOOL
```

The report includes repository visibility, default branch, description, file count, top-level paths, and file-extension counts. It only reads GitHub metadata and the repository tree; it does not download file contents, modify code, push, or deploy. Access to private repositories depends on the signed-in GitHub account's permissions. GitHub may truncate very large recursive tree responses; the report exposes this in `tree_truncated`.

## Select a registered project directly

```bash
python scripts/select_project.py mlbb
python scripts/select_project.py poodineh-school
```

This lookup confirms the registry entry only; it does not fetch files from the target repository. Never paste access tokens into task issues or chat.
