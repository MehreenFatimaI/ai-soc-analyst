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

## 4. The API behind the Next.js website

`python scripts/api.py` serves log analysis and the AI models; the website reaches it through `ANALYSIS_API_URL`.
The website lets only logged-in users use the AI models, but the API itself has no login. Keep it private to the
website: anyone who can reach it directly can use your AI provider quota.

## Safety notes for a public deployment

- Anyone with the URL can upload logs and use your AI provider quota. Keep the Space private, or remove the key
  if the demo is public.
- Only use synthetic or anonymised logs: uploaded logs are processed on the hosting provider's servers.
- Upload size is limited to 20 MB in `.streamlit/config.toml`; Streamlit usage statistics are off.
