# Junior AI Dev Web MVP

## What exists
A lightweight RTL Persian chat UI and Python standard-library server. The server calls OpenAI-compatible APIs and attempts fallback providers if the selected provider fails.

## Run locally
Requires Python 3.8+:
```bash
python app.py
``
Open http://localhost:8080

## API keys
Never paste keys into source code or commit them. Configure at least one environment variable before launching:
- `JUNIOR_GROQ_API_KEY`
- `JUNIOR_CLOD_API_KEY`
- `JUNIOR_OPENROUTER_API_KEY`
- `JUNIOR_GEMINI_API_KEY`

Optional model overrides: `JUNIOR_GROQ_MODEL`, `JUNIOR_CLOD_MODEL`, `JUNIOR_OPENROUTER_MODEL`, `JUNIOR_GEMINI_MODEL`.

Defaults are provisional. Confirm current model IDs, provider quotas, eligibility and terms before use. Provider catalog reference: https://github.com/mnfst/awesome-free-llm-apis . Free API availability can change; this starter does not promise unlimited or always-free inference.

## Security / limits
- Server binds to localhost only by default.
- API keys remain in server environment; browser never receives them.
- No chat persistence yet.
- This is an MVP: it does not yet read or modify GitHub repositories, run code, manage projects, or authenticate users.
- Do not expose this server publicly without authentication, rate limiting, secret management and request-size limits.
