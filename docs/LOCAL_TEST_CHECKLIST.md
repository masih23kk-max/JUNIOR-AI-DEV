# Local MVP Test Checklist

Use this checklist to smoke-test Junior AI Dev on your own machine before considering the MVP ready.

## Start

1. Install Python 3.8 or newer.
2. Copy `.env.example` to `.env`.
3. Add at least one provider API key. Anonymous OVHcloud may be available, but can be rate-limited.
4. Start with `python app.py`.
5. Open `http://localhost:8080` in your browser. Keep the server terminal open.

## Basic checks

- [ ] Workspace opens and displays correctly on desktop and mobile width.
- [ ] Provider status is shown; choosing an unconfigured provider gives a readable error.
- [ ] Send a short chat message and receive a response.
- [ ] Connect GitHub using Device Flow; verify repositories load after approval.
- [ ] Select a repository and branch; browse directories and open a text file.
- [ ] Ask Junior to draft a small change; inspect the summary, full content, and diff.
- [ ] Restore the original content and verify the editor returns to the loaded version.
- [ ] Save a reviewed change only after confirmation; verify the commit appears in GitHub.
- [ ] If the file changes on GitHub after loading, try saving the stale editor version; it should be rejected as a conflict (HTTP 409), not overwrite the newer file.
- [ ] Disconnect/restart the local app and verify the GitHub connection can be restored from the git-ignored local `.env`.

## Guardrails

- Do not put secrets into chat prompts or project files.
- Use a disposable test repository for initial save tests.
- The app is localhost-only and is not hardened for public deployment or multi-user use.
- No merge or deployment is performed by this checklist.

## Automated checks

Run locally:

```sh
python scripts/check_docs.py
python scripts/check_web_js.py
python -m unittest discover -s tests -v
```
