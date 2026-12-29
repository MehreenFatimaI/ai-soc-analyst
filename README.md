# AI SOC Analyst

An AI Tier-1 security analyst for small organisations. It reads server logs, finds attacks, maps them to
MITRE ATT&CK, explains them in plain language and recommends a response. A person approves every action.

## Status

- Log parsing for nginx/Apache access logs and Linux authentication logs.
- Detection rules D1 to D11, each mapped to a MITRE ATT&CK technique:

| Rule | Detects | Severity | ATT&CK |
| --- | --- | --- | --- |
| D1 | Brute-force login (5+ failures, gaps under 10 min) | Medium | T1110 |
| D2 | SQL injection | High | T1190 |
| D3 | Path traversal | High | T1190 |
| D4 | Command injection | High | T1190 |
| D5 | Cross-site scripting | Medium | T1190 |
| D6 | Sensitive file probe (.env, .git, backups) | Medium | T1595.003 |
| D7 | Attack tool user-agent (sqlmap, nikto, gobuster...) | Medium | T1595.002 |
| D8 | Web directory scanning (20+ 4xx, gaps under 2 min) | Medium | T1595.003 |
| D9 | Login succeeded after brute force | High | T1078 |
| D10 | Root shell opened with sudo | Medium | T1548.003 |
| D11 | Local account created or made admin | High | T1136.001 |

- Correlation: alerts that share a source IP, or a sudo alert by a user who just logged in through a
  suspicious login, are joined into one incident. Each incident lists its ATT&CK tactics in kill-chain order
  and becomes CRITICAL when a high-severity alert spans three or more tactics.
- AI analyst (Gemini, Groq, NVIDIA, Mistral, OpenRouter, OpenAI or Claude, whichever keys are set): explains each incident in plain
  language, cites MITRE ATT&CK, OWASP and response playbooks from `knowledge_docs/`, and recommends actions in priority order. Answers are validated: an
  invalid answer is retried once, references must come from the retrieved passages, a high-severity incident
  cannot be closed as a false positive by AI, and AI may lower the rule severity by one level at most.
  Log lines are redacted and fenced off as data before they reach the model.
- Website (Streamlit) with three pages:
  - Home: what the project does, why it exists, how it works, the RAG network and the current limits.
  - Check your logs: upload a log or pick a sample. The page shows a file summary, tables of incidents and log
    lines, graphs, and then each incident with its alerts, redacted evidence, AI analysis and a Markdown report.
    After an AI analysis, a network diagram shows which passages each alert retrieved and which ones the answer
    cites. Log text is always shown literally, never as links or formatting.
  - Contact us: prepares a message that the visitor sends from GitHub, or by email when `CONTACT_EMAIL` is set.
- Log chat: ask about a log in plain language ("Which IP failed to log in most often?"). The model reads the log
  only through seven read-only tools (overview, incidents, search, top values, line ranges, IP check), cites line numbers,
  sees redacted lines only, and declines questions that are not about the log. In the
  "Ask the log" tab or with `python scripts/chat.py <log file>`.
- IP reputation (offline): each source IP is classified (public, private, documentation, ...) and checked
  against local blocklists in `threat_intel/`. Shown in the dashboard and available to the chat. No IP is
  ever sent to an outside service.
- Guard mode: proposes containment for serious incidents (block attacker IPs, lock taken-over accounts) as
  iptables, ufw or nginx rules. A person approves every action and applies the reviewed file; nothing is run
  automatically. Internal and allowlisted addresses are never proposed, and unsafe account names never reach a
  command. `python scripts/guard.py <log> --watch` follows a live log and asks again when an incident is new
  or escalates; the dashboard has a "Guard mode" tab.
- MCP server: AI agents such as Claude Code can use the analyst's tools over the Model Context Protocol
  (list and open logs, incidents, search, top values, line ranges, IP reputation, containment proposals and AI
  analysis). Tools only read `.log`/`.txt` files inside one folder, are marked read-only, return redacted lines,
  and containment is only proposed, never applied. Add it to Claude Code with
  `claude mcp add ai-soc-analyst -- <python> scripts/mcp_server.py <log folder>`.
- Evaluation: 15 labelled synthetic scenarios in `eval/golden/` (benign traffic, tricky false-positive bait,
  slow scans, encoded payloads, two attackers at once, a prompt injection written into a log). Detection is
  scored per rule (precision and recall) and gates CI; `--ai` also scores the AI analyst and the log chat on
  a live model. Latest results: [docs/EVALUATION.md](docs/EVALUATION.md).

## Deployment

Docker, Hugging Face Spaces and Streamlit Community Cloud: see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Setup

Full guide, including where to get each provider's API key: [SETUP.md](SETUP.md).

```bash
uv venv .venv --python 3.12
uv pip install --python .venv -r requirements-dev.txt
pytest
python scripts/parse_logs.py samples/mixed_small.log
python scripts/detect.py samples/attack_scenario.log
python scripts/triage.py samples/attack_scenario.log
python scripts/analyse.py samples/attack_scenario.log   # needs an AI provider key in .env
streamlit run scripts/dashboard.py                       # website at http://localhost:8501
python scripts/guard.py samples/attack_scenario.log      # approve blocks; add --watch for live logs
python -m playwright install chromium && pytest -m e2e    # browser tests of the dashboard
python scripts/evaluate.py                               # detection scores, no AI
python scripts/evaluate.py --ai --report docs/EVALUATION.md
```

On OneDrive folders set `UV_LINK_MODE=copy` before installing.

Coding rules: [RULES.md](RULES.md).
