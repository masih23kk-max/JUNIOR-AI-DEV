# Task Request Intake

Copy and fill the short brief below when asking JUNIOR to work on a repository. If the conversation already makes a field clear, do not ask the user to repeat it.

## Brief
- **Repository:** `owner/repository`
- **Task type:** Bug / Feature / Refactor / Investigation / Documentation
- **Goal:** <what should be true after the work>
- **Current behavior:** <what happens now; for new features, write N/A>
- **Acceptance criteria:**
  - [ ] <observable requirement>
  - [ ] <observable requirement>
- **Constraints:** <platform, compatibility, free-only, deadline, etc.>
- **Permission boundary:** <explicitly allowed actions; default is scoped code/docs edits only>

## Assistant execution protocol
1. Inspect the repo and relevant docs before coding.
2. Summarize the plan briefly if the task is non-trivial.
3. Implement scoped edits; avoid unrelated cleanup.
4. Run checks that are available and appropriate.
5. Report changed paths, commit/patch reference, checks and outcomes, caveats, and user action needed.

## Default limits
- No secret handling or printing.
- No production deploy, destructive database operation, billing change, or irreversible action without explicit approval.
- No claim of background/persistent operation unless a configured automation is confirmed.
- If a check cannot run in the available environment, say so plainly and give a next step.
