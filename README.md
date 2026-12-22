# AI SOC Analyst

An AI Tier-1 security analyst for small organisations. It reads server logs, finds attacks, maps them to
MITRE ATT&CK, explains them in plain language and recommends a response. A person approves every action.

## Status

Sprint 0: log parsing for nginx/Apache access logs and Linux authentication logs, plus the redactor,
knowledge base and Gemini client carried over from Agent Black Box.

## Setup

```bash
uv venv .venv --python 3.12
uv pip install --python .venv -r requirements-dev.txt
pytest
python scripts/parse_logs.py samples/mixed_small.log
```

On OneDrive folders set `UV_LINK_MODE=copy` before installing.

Coding rules: [RULES.md](RULES.md).
