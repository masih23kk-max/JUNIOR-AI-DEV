# Standard Development Workflow

Use this sequence for every task.

1. **Understand:** identify the target repository, relevant files, behavior, and constraints.
2. **Inspect:** read existing code and project docs before proposing changes.
3. **Plan:** list small, ordered edits and acceptance criteria.
4. **Implement:** make the smallest coherent change; preserve existing conventions.
5. **Verify:** run relevant tests, lint, or build commands when available.
6. **Review:** check diff scope, security, regressions, and accidental secrets.
7. **Report:** summarize files changed, behavior, checks executed, outcomes, and remaining manual steps.

## Safety rules
- Do not commit credentials, API keys, tokens, private data, or environment files.
- Do not delete, overwrite, deploy, migrate production data, or change billing without explicit approval.
- Never say a test passed unless it was actually run and its result observed.
- If the environment cannot run the project, state that and provide the exact next verification step.
- For broad requests, split work into independently reviewable tasks.
