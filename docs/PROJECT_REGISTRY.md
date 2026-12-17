# Project Registry

The canonical list of projects is `config/projects.json`. Each entry has:

- `id`: stable lowercase kebab-case identifier used by Junior commands.
- `repository`: GitHub repository in `owner/name` form.
- `visibility`: `public`, `private`, or `internal` (informational metadata).
- `default_branch`: expected default branch name.

## Add a project

1. Add one object to `projects` in `config/projects.json`.
2. Choose a unique ID and repository path; keep visibility and branch metadata accurate.
3. Run `python scripts/junior.py validate-registry`.
4. Run `python -m unittest discover -s tests -v`.
5. Update this document or the project registry notes if the project needs special access/setup instructions.

The registry is a catalog, not an access grant. Commands that inspect remote repositories still require GitHub CLI authentication and the account's repository permissions. Never store credentials or tokens in this file.
