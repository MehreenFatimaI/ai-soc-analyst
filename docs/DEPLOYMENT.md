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

## 4. The Next.js website with the API (Vercel)

One Vercel project runs both parts as [services](https://vercel.com/docs/services), described in `vercel.json`: `web`
is public, and `api` can only be reached by `web`. Vercel gives the website the address of the API in
`ANALYSIS_API_URL`, so do not set that variable yourself.

1. In the project's **Build and Deployment** settings leave the **Root Directory** empty.
2. Create a random key of at least 32 characters. The hosted API does not start without one.
3. Add these environment variables: `ANALYSIS_API_KEY` (the key from step 2), the key of each AI provider you use,
   optionally its model, such as `CLAUDE_MODEL`, and the two Supabase values from `web/.env.example`.
4. Deploy, then upload `samples/attack_scenario.log` on the website. It must show 9 alerts.

Never give the secret keys a name that starts with `NEXT_PUBLIC_`, because those are visible to every visitor.
On your own computer no key is needed: `python scripts/api.py` answers only that computer unless you set `HOST`.
Set `ANALYSIS_API_KEY` too if you do.

## Safety notes for a public deployment

- Anyone with the URL can upload logs and use your AI provider quota. Keep the Space private, or remove the key
  if the demo is public.
- Only use synthetic or anonymised logs: uploaded logs are processed on the hosting provider's servers.
- Upload size is limited to 20 MB in `.streamlit/config.toml`; Streamlit usage statistics are off.
