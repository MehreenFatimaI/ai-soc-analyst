import pathlib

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
