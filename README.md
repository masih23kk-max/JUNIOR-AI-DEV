# JUNIOR AI Dev

**A free-first development workspace to help accelerate multiple software projects.**

JUNIOR AI Dev is designed to help its owner inspect GitHub repositories, plan work, implement focused changes, review code, diagnose failures, and prepare tests—across projects rather than being tied to one application.

## Guiding principles

- **Free-first:** prefer free tools and existing account access; do not assume paid APIs, hosting, or CI.
- **Multi-project:** support repositories such as MLBB, POODINEH_SCHOOL, and other apps through a project registry.
- **Safe changes:** inspect before modifying; keep changes scoped; never expose secrets; ask before destructive or production actions.
- **Honest execution:** distinguish work actually performed from recommendations. No claim of background autonomy unless a configured service is running.
- **Mobile-friendly:** workflows should be manageable from an iPhone, with GitHub as the shared workspace.
- **Test and verify:** run available checks where possible and report what could and could not be tested.

## Current tools

- **Junior Web Workspace:** Persian RTL chat, provider fallback, GitHub repository browser/editor, project-specific guidance, AI-generated full-file drafts, unified diff review, and read-only project CI health dashboard. See [Web MVP Setup](docs/WEB_MVP.md).
- **Project Inspector:** read-only structure scan, stack hints, and JSON report. See [Quick Start](docs/QUICK_START.md).
- **Task Validator:** checks that task requests include essential details and acceptance criteria.
- **Automated tests:** documentation checks, browser JavaScript syntax validation, and Python unit tests run in GitHub Actions.

## Run the web workspace locally

1. Install Python 3.8 or newer.
2. Copy `.env.example` to `.env` and add a provider API key. OVHcloud and Kilo Code are configured as keyless free-first fallback endpoints (both have rate limits and availability can change). OVHcloud anonymous access is limited to 2 requests/minute per IP/model; Kilo's anonymous gateway uses its required fixed anonymous token.
3. Add a GitHub fine-grained token in `.env` for repository browsing and saving. Limit it to selected repositories with Contents read/write and Metadata read-only.
4. Run `python app.py` and open http://localhost:8080.

Keep `.env` private. It is ignored by Git. The app binds to localhost and is not ready for public deployment or multi-user access.

## Initial scope

1. Project registry and onboarding notes.
2. Task workflow: understand → plan → edit → verify → summarize.
3. Repository-specific instructions and checklists.
4. Later: optional automation through GitHub Actions or n8n, using free tiers where practical.

## Status

The first local web MVP is implemented in the feature PR; live provider and GitHub connections still require the owner's own credentials. See [Roadmap](docs/ROADMAP.md), [Project Registry](docs/PROJECTS.md), [Quick Start](docs/QUICK_START.md), and [Web MVP Setup](docs/WEB_MVP.md).

## License

MIT (subject to the repository's selected license file).
