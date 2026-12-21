# Junior AI Dev Web MVP + GitHub editor

## Run locally
Requires Python 3.8+. Copy `.env.example` to `.env`, add your provider key and GitHub token, then run `python app.py` and open http://localhost:8080. The app reads `.env` automatically; existing shell environment variables take precedence.

**Windows quick launch:** Double-click `run_windows.bat`. On its first run it creates `.env` and opens it in Notepad; add your provider API key and GitHub token, save, and double-click the launcher again. It starts the local server and opens the browser. Keep the server console window open while testing. If Python is not found, install Python 3.8+ and add it to PATH. You can also use Command Prompt: `copy .env.example .env`, edit `.env` in Notepad, then run `python app.py`.

## Provider API keys
Configure at least one server environment key: `JUNIOR_CLOD_API_KEY`, `JUNIOR_OPENROUTER_API_KEY`, `JUNIOR_ZAI_API_KEY`, `JUNIOR_AXFORGE_API_KEY`, `JUNIOR_CLOUDFLARE_API_TOKEN` + `JUNIOR_CLOUDFLARE_ACCOUNT_ID`, `JUNIOR_GEMINI_API_KEY`, or `JUNIOR_GROQ_API_KEY`. OVHcloud AI Endpoints also provides an anonymous EU endpoint that requires no key. Optional model overrides use the matching `JUNIOR_*_MODEL` variable. Verify provider models, limits, and terms: free offerings change over time. The built-in catalog currently includes CLōD, OpenRouter, Z.AI, AxForge, Cloudflare Workers AI, OVHcloud AI Endpoints, Gemini, and Groq. Automatic fallback tries OVHcloud first, then CLōD/OpenRouter/Z.AI/AxForge/Cloudflare/Gemini, with Groq as a later fallback. The free list notes that AxForge requires a card check (not charged), and Gemini free-tier quota/terms vary by region and account. Catalog: https://github.com/mnfst/awesome-free-llm-apis.

OVHcloud AI Endpoints offers a no-key anonymous tier with a low request rate, hosted in EU data centers. Cloudflare Workers AI needs an Account ID and an API token; its free daily allowance is shared across models and requests above the free limit are refused rather than billed. Google says Gemini API free tier is available to EEA developers, but its terms require paid services when an API client is made available to users in the EEA, UK, or Switzerland; check these terms before sharing or deploying a Gemini-enabled client.

AxForge model default uses the provider's published model ID `qwen3.8-27b-nvfp4`. The upstream free-API catalog lists AxForge's free allowance after a card check; verify the live terms before enabling.

Gemini model default uses `gemini-3.5-flash-lite`; Google recommends this newer option for new projects instead of the legacy 2.5 Flash-Lite model.

## GitHub connection (required for repository editor)
1. Create a GitHub fine-grained personal access token in your own account, limited to selected repositories.
2. Grant **Contents: Read and write**, **Metadata: Read-only**, and **Actions: Read-only** on those repos. Actions read access is used only by the read-only project health dashboard; no Actions write permission is needed.
3. Set the token as `JUNIOR_GITHUB_TOKEN` in the local `.env` file. Never place it in frontend files or commit it to this repo; `.env` is excluded by `.gitignore`.
4. Restart the server. In UI choose **مدیریت GitHub**, select a repository, browse folders and files in the repository browser or enter a file path (e.g. `README.md`), load, edit, then click save. The UI confirms before committing.

The repository editor includes a folder/file browser. Choose a repository and branch, open folders, and click a file to load it into the editor.

## Chat with repository context
In the assistant workspace, load repositories, choose a repo and branch, and enter a file path. The file is read server-side and supplied to the model as untrusted context (up to 60,000 characters). The model can explain and propose changes. In the GitHub editor, enter an edit instruction and generate a full-file draft. Review or restore the original text, then save explicitly after the confirmation prompt; generating a draft never commits automatically.

## AI-assisted file edits
After loading a text file in the GitHub editor, enter an instruction and select **Build AI draft**. Junior reads the selected file and returns a full-file proposal. Review the unified diff and full proposed text in the editor, then commit only by using the separate save action. The AI edit endpoint does not write to GitHub.

## Security limitations
- Server binds to localhost only; do not expose publicly as-is.
- GitHub token is server-side; UI does not receive it. It grants write access to selected repos, so restrict its scope and revoke it when no longer needed.
- No user authentication, request rate limiting, history persistence, multi-user isolation, or automated code execution currently.
- File read/write currently supports text files up to about 1 MB; save uses GitHub contents API and commits to the selected branch. Save checks the GitHub blob SHA captured when the file was loaded and refuses stale writes with a reload warning.
- Chat context: in the assistant workspace, load repositories, select a repository and branch, then enter a file path (for example `app.py`). The selected text file is fetched server-side and included as untrusted context for that chat request. The model can analyze it and suggest edits; changes are still saved explicitly through the GitHub editor with a confirmation.

## Project-specific assistant guidance
When a registered repository is selected in the chat context, Junior automatically loads its owner-maintained guidance from `config/project_profiles.json`. The current profiles cover MLBB, POODINEH_SCHOOL, and Tropical Fruit Platform. The file path is optional: selecting a repository alone is enough to apply its project purpose, guardrails, and preferred workflow. When a file path is also selected, that file is added as untrusted code/data context. The same project profile is automatically applied to AI edit drafts based on the target repository. Each profile also separates verified current implementation from intended direction and includes a verified stack, regression guardrails, known risks, and relevant verification commands. Projects without a profile continue to use the general coding instructions.

The project health dashboard only queries the configured default branch for each registered repository; it does not let stale feature-branch runs replace the main-branch status.
