# Repository Inspection Checklist

Use this before coding in any registered project. Record evidence; do not assume a stack or entry point.

## Identity and scope
- [ ] Confirm repository and default branch.
- [ ] Restate the requested outcome and identify out-of-scope work.
- [ ] Check working tree / recent commit context where available.

## Project structure
- [ ] Read README and project-specific instructions (for example `AGENTS.md`).
- [ ] Identify application entry points and major modules.
- [ ] Identify runtime, language, framework, package manager, and versions from manifests.
- [ ] Locate environment/config files without printing secrets.
- [ ] Locate tests, lint, type-check, build, and run commands.

## Risk and compatibility
- [ ] Identify database/schema or API contracts affected.
- [ ] Consider compatibility with the user's target environment/devices.
- [ ] Identify security/privacy implications and secret handling.
- [ ] Check whether a change could delete data, alter permissions, deploy, or incur cost.

## Before implementation
- [ ] Define acceptance criteria.
- [ ] Choose the smallest files/change set.
- [ ] Establish a baseline or note why checks cannot run.

## After implementation
- [ ] Review diff for unrelated changes and accidental secrets.
- [ ] Run applicable checks; report exact commands and observed outcomes.
- [ ] Record unverified risks and required manual steps in `docs/CHANGE_REPORT_TEMPLATE.md`.
