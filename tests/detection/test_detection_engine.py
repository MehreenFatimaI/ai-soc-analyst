import pathlib

from socanalyst.detection import DetectionEngine
from socanalyst.parsers import AuthLogParser, LogReader, WebAccessParser

SAMPLE = pathlib.Path(__file__).resolve().parents[2] / "samples" / "mixed_small.log"


def test_engine_finds_every_attack_in_the_sample_log():
    reader = LogReader([WebAccessParser(), AuthLogParser(year=2026)])
    events = reader.read_file(str(SAMPLE)).events

    alerts = DetectionEngine().run(events)

    assert [alert.rule_id for alert in alerts] == ["D2", "D7", "D6", "D10"]
    assert [alert.line_numbers[0] for alert in alerts] == sorted(alert.line_numbers[0] for alert in alerts)


def test_engine_with_custom_rules():
    assert DetectionEngine(rules=[]).run([]) == []


def test_full_attack_scenario_raises_every_expected_alert():
    reader = LogReader([WebAccessParser(), AuthLogParser(year=2026)])
    result = reader.read_file(str(SAMPLE.with_name("attack_scenario.log")))

    alerts = DetectionEngine().run(result.events)

    assert result.skipped_lines == []
    assert {alert.rule_id for alert in alerts} == {"D1", "D2", "D3", "D6", "D7", "D8", "D9", "D10", "D11"}
    assert all(alert.src_ip != "192.0.2.10" for alert in alerts)
