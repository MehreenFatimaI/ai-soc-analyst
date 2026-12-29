# Setup

AI SOC Analyst runs on Windows, Linux and macOS with Python 3.12, or in Docker. Detection, the dashboard,
guard mode and evaluation work without any API key; an AI provider key adds the AI analyst and the log chat.

## 1. Requirements

| Tool | Version | Needed for |
| --- | --- | --- |
| Python | 3.12 | Everything |
| [uv](https://docs.astral.sh/uv/) (recommended) or pip | latest | Installing packages |
| Git | any | Getting the code |
| Docker Desktop | optional | Running the container |

## 2. Install

Windows (PowerShell):

```powershell
git clone <repository url> ai-soc-analyst
cd ai-soc-analyst
$env:UV_LINK_MODE = "copy"        # needed when the folder is inside OneDrive
uv venv .venv --python 3.12
uv pip install --python .venv -r requirements-dev.txt
.venv\Scripts\activate
```

Linux or macOS:

```bash
git clone <repository url> ai-soc-analyst && cd ai-soc-analyst
uv venv .venv --python 3.12
uv pip install --python .venv -r requirements-dev.txt
source .venv/bin/activate
```

Without uv: `python -m venv .venv`, activate it, then `pip install -r requirements-dev.txt`.

Check the install (no key needed):

```bash
pytest
python scripts/triage.py samples/attack_scenario.log
```

## 3. AI provider keys

Copy the example settings file, then fill in one or more keys:

```bash
cp .env.example .env              # Windows: copy .env.example .env
```

| Provider | Variable | Where to get the key | Default model | Cost |
| --- | --- | --- | --- | --- |
| Google Gemini | `GEMINI_API_KEY` | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) | `gemini-3.5-flash-lite` | Free tier |
| Groq | `GROQ_API_KEY` | [console.groq.com/keys](https://console.groq.com/keys) | `openai/gpt-oss-120b` | Free tier |
| NVIDIA | `NVIDIA_API_KEY` | [build.nvidia.com](https://build.nvidia.com/) (API keys) | `nvidia/nemotron-3.5-lightning-30b-a3b` | See the provider's terms |
| Mistral | `MISTRAL_API_KEY` | [console.mistral.ai](https://console.mistral.ai/) (API keys) | `mistral-small-latest` | Free mode with limits |
| OpenRouter | `OPENROUTER_API_KEY` | [openrouter.ai/keys](https://openrouter.ai/keys) | `nvidia/nemotron-3.5-super-vl:free` | Free models, limited requests per day |
| OpenAI | `OPENAI_API_KEY` | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) | `gpt-6-luna` | Paid per token |
| Anthropic Claude | `ANTHROPIC_API_KEY` | [platform.claude.com](https://platform.claude.com/) (API keys) | `claude-opus-5-6` | Paid per token |

How the provider is chosen:

- Only providers whose key is set are offered; an empty key means that provider is off.
- The **Check your logs** page has an **AI model** picker with every available provider.
- Scripts and the MCP server use `LLM_PROVIDER` (`gemini`, `groq`, `nvidia`, `mistral`, `openrouter`, `openai` or `claude`); without it they
  use the first available one in the order of the table above.
- Change a provider's model with its `_MODEL` variable, such as `GEMINI_MODEL` or `OPENROUTER_MODEL`.

For one command only (PowerShell): `$env:LLM_PROVIDER = "groq"; python scripts/chat.py samples/attack_scenario.log`.

Billing notes:

- A ChatGPT subscription (Plus or Pro) does not include API usage. The OpenAI API is billed separately on
  platform.openai.com and needs credit there.
- Claude API usage is billed to a Claude Console organization, separate from a claude.ai plan. Some claude.ai
  plans include monthly API credits that you claim on claude.ai.
- `claude-opus-5-6` needs the Console organization to keep 30-day data retention. Under zero data retention,
  set `CLAUDE_MODEL=claude-opus-5-5`.
- With Claude, a declined request is retried on a fallback model chosen by the API (server-side fallbacks),
  because security logs can look like attack instructions.

Free tiers can use what you send to train their models. Check the provider's terms first, and use only
synthetic logs with a free tier if you are not sure.

Privacy: only the redacted log lines of the incident you analyse, or the lines the chat looks up, are sent to
the chosen provider. Passwords, tokens and keys are replaced before sending. Use synthetic or anonymised logs
with paid or cloud providers if your logs hold personal data.

## 4. Run

| What | Command |
| --- | --- |
| Website | `streamlit run scripts/dashboard.py`, then open http://localhost:8501 |
| Rule results for a log | `python scripts/triage.py <log file>` |
| AI analysis of the top incidents | `python scripts/analyse.py <log file> [count]` |
| Chat with a log in the terminal | `python scripts/chat.py <log file>` |
| Guard mode (approve each block) | `python scripts/guard.py <log file> [--watch]` |
| Detection scores | `python scripts/evaluate.py` |
| AI scores and report | `python scripts/evaluate.py --ai --report docs/EVALUATION.md` |

The first AI analysis builds the local knowledge base in `chroma_db/` (ChromaDB vector store), which takes a
minute once.

## 5. Docker

```bash
docker compose up --build         # reads the keys from .env; open http://localhost:8501
```

The keys are passed at run time and are never copied into the image. Hosting options are in
[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## 6. MCP server for Claude Code

```bash
claude mcp add ai-soc-analyst -- <full path to .venv python> <full path to scripts/mcp_server.py> <log folder>
```

Claude Code can then list and open logs in that folder, search them and propose containment. The server uses
the same `.env` keys for its `analyse_incident` tool.

## 7. Browser tests

```bash
python -m playwright install chromium
pytest -m e2e
```

## Troubleshooting

| Problem | Fix |
| --- | --- |
| "AI is off" | No key in `.env`, or the dashboard was started before the key was added: restart it |
| `rejected the API key` | The key is wrong or revoked; create a new one |
| `rate limit or credit limit reached` | Wait a minute on free tiers; on OpenAI and Claude check the account's API credit |
| `404` or model not found | The default model was retired; set a current one in `*_MODEL` |
| Install fails on OneDrive with a link error | Set `UV_LINK_MODE=copy` before installing |
| Port 8501 in use | `streamlit run scripts/dashboard.py --server.port 8502` |
