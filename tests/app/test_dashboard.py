import pathlib

import pytest
from streamlit.testing.v1 import AppTest

from socanalyst.llm import PROVIDERS

SCRIPT = str(pathlib.Path(__file__).resolve().parents[2] / "scripts" / "dashboard.py")


@pytest.fixture
def app(monkeypatch):
    # An empty key that is already set is not replaced by a value from .env.
    for provider in PROVIDERS:
        monkeypatch.setenv(provider.key_variable, "")
    return AppTest.from_file(SCRIPT, default_timeout=120)


def test_sample_log_shows_incidents(app):
    app.run()

    assert not app.exception
    metrics = {metric.label: metric.value for metric in app.metric}
    assert metrics["Alerts"] == "9"
    assert metrics["Incidents"] == "2"
    assert metrics["Critical"] == "1"
    assert app.selectbox[0].value.startswith("INC-002")


def test_choosing_another_incident_shows_its_alerts(app):
    app.run()
    app.radio[0].set_value("attack_scenario.log").run()
    app.selectbox[0].set_value(app.selectbox[0].options[1]).run()

    assert not app.exception
    assert any(value.startswith("INC-001 · 203") for value in app.subheader.values)


def test_ai_panel_explains_how_to_turn_it_on(app):
    app.run()

    assert any("AI analyst is off" in info.value for info in app.info)
    assert not app.button


def test_chat_tab_explains_how_to_turn_it_on(app):
    app.run()

    assert [tab.label for tab in app.tabs] == ["🚨 Incidents", "💬 Ask the log", "🛡️ Guard mode"]
    assert any("Chat needs the AI analyst" in info.value for info in app.info)


def test_incident_shows_threat_intel(app):
    app.run()

    assert any("198.51.100.23 is on the blocklist(s) ssh" in warning.value for warning in app.warning)


def test_guard_tab_writes_only_approved_rules(app):
    app.run()
    assert not app.code or "iptables" not in app.code[-1].value

    blocks = [box for box in app.checkbox if box.label.startswith("Block IP 198")]
    blocks[0].check().run()

    rules = app.code[-1].value
    assert "iptables -I INPUT -s 198.51.100.23 -j DROP" in rules
    assert "203.0.113.7" not in rules


def test_model_picker_lists_only_providers_with_a_key(app, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-groq")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-claude")
    monkeypatch.setenv("LLM_PROVIDER", "claude")

    app.run()

    picker = next(box for box in app.sidebar.selectbox if box.label == "Model")
    assert picker.options == ["Groq (openai/gpt-oss-120b)", "Anthropic Claude (claude-opus-5-6)"]
    assert picker.value == "claude"
