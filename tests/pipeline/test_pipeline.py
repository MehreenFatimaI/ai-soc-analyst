import pathlib
from datetime import datetime

from socanalyst.config import Settings
from socanalyst.pipeline import TriagePipeline

SAMPLES = pathlib.Path(__file__).resolve().parents[2] / "samples"


def test_pipeline_turns_a_log_into_incidents():
    result = TriagePipeline().run_file(str(SAMPLES / "attack_scenario.log"))

    assert len(result.events) == 38
    assert result.skipped_lines == []
    assert len(result.alerts) == 9
    assert [incident.severity.name for incident in result.incidents] == ["CRITICAL", "HIGH"]


def test_pipeline_on_clean_traffic_finds_nothing():
    lines = ['192.0.2.10 - - [22/Dec/2026:10:00:00 +0500] "GET / HTTP/1.1" 200 512 "-" "Mozilla/5.0"'] * 3

    result = TriagePipeline().run_lines(lines)

    assert (len(result.events), result.alerts, result.incidents) == (3, [], [])


def test_settings_read_the_environment(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")

    settings = Settings.from_environment()

    choice = settings.ai.find("gemini")
    assert (choice.api_key, choice.model) == ("test-key", "gemini-test")
    assert settings.knowledge_dir.endswith("knowledge_docs")


def test_pipeline_detects_an_attack_behind_an_escaped_quote():
    line = r'203.0.113.7 - - [22/Dec/2026:10:00:00 +0000] "GET /?q=\" union select 1 HTTP/1.1" 200 5 "-" "Mozilla/5.0"'

    result = TriagePipeline().run_lines([line])

    assert result.skipped_lines == []
    assert [alert.rule_id for alert in result.alerts] == ["D2"]


def test_pipeline_reads_a_log_that_mixes_time_formats():
    message = "web01 sshd[1]: Failed password for root from 198.51.100.23 port 1 ssh2"
    year = datetime.now().year
    lines = [f"Dec 22 10:00:0{i} {message}" for i in range(3)]
    lines += [f"{year}-12-22T10:00:0{i}+05:00 {message}" for i in range(3, 6)]

    alerts = TriagePipeline().run_lines(lines).alerts

    assert [alert.rule_id for alert in alerts] == ["D1"]
    assert (alerts[0].last_seen - alerts[0].first_seen).total_seconds() == 5
