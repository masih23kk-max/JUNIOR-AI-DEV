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
