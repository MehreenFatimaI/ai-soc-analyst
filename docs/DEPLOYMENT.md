# Deployment

The dashboard is a Streamlit app. Choose one of the options below. In every option the AI provider keys
(see [SETUP.md](../SETUP.md)) are given as secrets or
environment variables and never committed. Without a key the rule-based triage, guard mode and
evaluation still work; only the AI analyst and the chat are off.

## 1. Docker on your own machine or server

```bash
docker compose up --build        # reads the AI provider keys from .env if the file exists
# open http://localhost:8501
```

Without compose:

```bash
docker build -t ai-soc-analyst .
docker run -p 8501:8501 --env-file .env ai-soc-analyst
```

The image runs as an unprivileged user, has a health check on `/_stcore/health`, and never contains `.env`,
tests or the local knowledge base (it is rebuilt from `knowledge_docs/` on first use).

## 2. Hugging Face Spaces (free, public URL)

1. Sign in at huggingface.co and create a new Space with the **Docker** SDK.
2. Push this repository to the Space, replacing its `README.md` with `deploy/huggingface/README.md`
   (the front matter tells Spaces to build the Dockerfile and use port 8501).
3. In the Space settings, add a secret for each provider key you use, such as `GROQ_API_KEY`.
4. The Space builds the image and shows the dashboard at its URL.

## 3. Streamlit Community Cloud (free, from GitHub)

1. Push the repository to GitHub.
2. At share.streamlit.io choose **New app**, pick the repository and branch, and set the main file to
   `scripts/dashboard.py`. Under advanced settings choose Python 3.12.
3. Add the secrets, for example `GROQ_API_KEY = "..."`.

## 4. The API behind the Next.js website (Vercel)

The website and the API are two Vercel projects made from this repository. The API needs a shared key, because
anyone who could call it freely would use up your AI provider quota.

1. Create a random key of at least 32 characters. The hosted API does not start without one.
2. In Vercel choose **Add New > Project**, import this repository again and keep the **Root Directory** at the top of
   the repository. Choose **FastAPI** as the framework. `pyproject.toml` sets the packages (`requirements-api.txt`)
   and the entry point. Do not add a `vercel.json` at the top of the repository: the website's project reads it too.
3. Add these environment variables to the new project: `ANALYSIS_API_KEY` (the key from step 1), the key of each AI
   provider you use, and optionally its model, such as `CLAUDE_MODEL`. Then deploy.
4. Open `/health` on the new address. It must show `{"status":"ok"}`, and `/v1/models` must ask for a key.
5. In the website's project set `ANALYSIS_API_URL` (the new address, without a slash at the end) and the same
   `ANALYSIS_API_KEY`. Redeploy the website.

Never give these variables a name that starts with `NEXT_PUBLIC_`, because those are visible to every visitor.
On your own computer no key is needed: `python scripts/api.py` answers only that computer unless you set `HOST`.
Set `ANALYSIS_API_KEY` too if you do.

## Safety notes for a public deployment

- Anyone with the URL can upload logs and use your AI provider quota. Keep the Space private, or remove the key
  if the demo is public.
- Only use synthetic or anonymised logs: uploaded logs are processed on the hosting provider's servers.
- Upload size is limited to 20 MB in `.streamlit/config.toml`; Streamlit usage statistics are off.
