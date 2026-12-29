import pytest
from streamlit.testing.v1 import AppTest

from socanalyst.llm import PROVIDERS


def logs_page():
    from socanalyst.app.dashboard import Dashboard
    from socanalyst.config import Settings

    Dashboard(Settings.from_environment()).render()


@pytest.fixture
def empty_page(monkeypatch):
    for provider in PROVIDERS:
        monkeypatch.setenv(provider.key_variable, "")
    return AppTest.from_function(logs_page, default_timeout=120).run()


@pytest.fixture
def app(empty_page):
    return selectbox(empty_page, "Or try a sample log").set_value("attack_scenario.log").run()


def selectbox(app, label):
    return next(box for box in app.selectbox if box.label == label)


def test_page_asks_for_a_file_first(empty_page):
    assert not empty_page.exception
    assert any("Upload a log file" in info.value for info in empty_page.info)
    assert not empty_page.metric


def test_file_is_shown_as_tables_then_graphs_then_incidents(app):
    assert [header.value for header in app.header] == ["Your file", "Data in the file", "Graphs", "Investigate"]
    log_lines = app.dataframe[1].value
    assert len(log_lines) == 38
    assert log_lines["Finding"].value_counts()["Suspicious"] > 0


def test_page_shows_sample_logs_without_attacks(empty_page, monkeypatch, tmp_path):
    (tmp_path / "quiet.log").write_text(
        '192.0.2.10 - - [22/Dec/2026:10:00:00 +0500] "GET / HTTP/1.1" 200 5120 "-" "Mozilla/5.0"\n', encoding="utf-8")
    monkeypatch.setattr("socanalyst.app.dashboard.SAMPLES_DIR", str(tmp_path))
    empty_page.run()

    page = selectbox(empty_page, "Or try a sample log").set_value("quiet.log").run()

    assert not page.exception
    assert any("No attacks found" in message.value for message in page.success)


def test_sample_log_shows_incidents(app):
    assert not app.exception
    metrics = {metric.label: metric.value for metric in app.metric}
    assert metrics["Alerts"] == "9"
    assert metrics["Incidents"] == "2"
    assert metrics["Critical"] == "1"
    assert selectbox(app, "Open an incident").value.startswith("INC-002")


def test_choosing_another_incident_shows_its_alerts(app):
    picker = selectbox(app, "Open an incident")
    picker.set_value(picker.options[1]).run()

    assert not app.exception
    assert any(value.startswith("INC-001 · 203") for value in app.subheader.values)


def test_ai_panel_explains_how_to_turn_it_on(app):
    assert any("AI analyst is off" in info.value for info in app.info)
    assert not app.button


def test_chat_tab_explains_how_to_turn_it_on(app):
    assert [tab.label.split(": ")[1] for tab in app.tabs] == ["Incidents", "Ask the log", "Guard mode"]
    assert any("Chat needs the AI analyst" in info.value for info in app.info)


def test_incident_shows_threat_intel(app):
    assert any("198.51.100.23 is on the blocklist(s) ssh" in warning.value for warning in app.warning)


def test_guard_tab_writes_only_approved_rules(app):
    assert not app.code or "iptables" not in app.code[-1].value

    blocks = [box for box in app.checkbox if box.label.startswith("Block IP 198")]
    blocks[0].check().run()

    rules = app.code[-1].value
    assert "iptables -I INPUT -s 198.51.100.23 -j DROP" in rules
    assert "203.0.113.7" not in rules


def test_model_picker_lists_only_providers_with_a_key(empty_page, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-groq")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-claude")
    monkeypatch.setenv("LLM_PROVIDER", "claude")

    picker = selectbox(empty_page.run(), "AI model")
    assert picker.options == ["Groq (openai/gpt-oss-120b)", "Anthropic Claude (claude-opus-5-6)"]
    assert picker.value == "claude"
