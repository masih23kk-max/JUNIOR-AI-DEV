# Automation Architecture (Free-first)

## Decision for the first iteration

Use GitHub as the shared control plane and use ChatGPT's connected GitHub integration for assisted repository inspection and scoped edits when the user requests work. Add GitHub Actions for deterministic checks only; these checks do not require an AI API key.

Use n8n only as a later optional orchestration layer. Its self-hosted Community edition is free, but requires infrastructure and ongoing maintenance. n8n Cloud is a paid product after its trial. The current Windows 7 PC is not a suitable default host for a modern Docker-based n8n deployment; do not make that PC a required always-on node.

## Building blocks

- **GitHub repository:** project documentation, issue intake, workflow definitions, versioned artifacts.
- **GitHub Actions:** public repository CI checks; use only deterministic tests that need no paid API. Verify account and runner conditions before enabling.
- **ChatGPT GitHub connection:** assistant can access repositories and make file changes with user-directed scope; this is interactive, not a persistent unattended daemon.
- **n8n (optional later):** connect GitHub events to notifications and routing if a suitable free always-on host becomes available.
- **AI API:** intentionally not required in the initial setup; AI-enabled workflows may need a model/API provider and can introduce cost.

## Initial event flow

1. User asks for a task in ChatGPT or opens a GitHub issue.
2. Assistant identifies the target repository and inspects existing code/docs.
3. Changes are made in a scoped manner through connected GitHub tools.
4. GitHub Actions runs deterministic repository checks on push/PR.
5. Assistant reports changed files and actual check results; human reviews and approves sensitive/deployment actions.

## Constraints and truthfulness

- GitHub Actions minutes for public repositories are stated as free on GitHub's pricing page, but usage policies and account limits still apply.
- A workflow does not itself supply AI reasoning; avoid adding API-key-dependent automation until explicitly chosen.
- No continuous background coding is claimed. Background automation requires an enabled workflow and an available runner/host.
- Keep tokens and credentials in GitHub Secrets or connected app permissions; never store them in committed files.

## Sources
- GitHub pricing: https://github.com/pricing
- GitHub Actions billing: https://docs.github.com/en/actions/concepts/billing-and-usage
- n8n deployment options: https://docs.n8n.io/hosting/
- n8n free self-hosted edition overview: https://docs.n8n.io/choose-n8n/
