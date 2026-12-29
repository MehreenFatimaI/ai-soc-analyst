import json
import pathlib

from socanalyst.api import OverviewBuilder
from socanalyst.detection import default_rules
from socanalyst.pipeline import TriagePipeline
from socanalyst.privacy import Redactor

ROOT = pathlib.Path(__file__).resolve().parents[2]


def build(lines: list[str]) -> dict:
    return OverviewBuilder(Redactor()).build("test.log", TriagePipeline().run_lines(lines))


def sample() -> dict:
    lines = (ROOT / "samples" / "attack_scenario.log").read_text(encoding="utf-8").splitlines()
    return OverviewBuilder(Redactor()).build("attack_scenario.log", TriagePipeline().run_lines(lines))


def test_overview_matches_the_triage_result():
    overview = sample()

    assert (overview["lines_read"], overview["lines_unreadable"], overview["alert_count"]) == (38, 0, 9)
    assert overview["log_sources"] == {"web": 25, "auth": 13}
    assert (overview["rules_triggered"], overview["rules_total"]) == (9, 11)
    assert [incident["severity"] for incident in overview["incidents"]] == ["critical", "high"]


def test_timeline_keeps_quiet_steps_and_counts_every_line():
    timeline = sample()["timeline"]

    assert sum(bar["normal"] + bar["suspicious"] for bar in timeline) == 38
    assert any(bar["normal"] + bar["suspicious"] == 0 for bar in timeline)


def test_log_spanning_centuries_keeps_the_timeline_short():
    line = '203.0.113.9 - - [22/Dec/{}:10:00:00 +0500] "GET / HTTP/1.1" 200 1 "-" "x"'

    assert len(build([line.format(year) for year in ("1000", "2026", "9000")])["timeline"]) == 3


def test_empty_log_gives_an_empty_overview():
    overview = build([])

    assert (overview["period"], overview["timeline"], overview["incidents"]) == (None, [], [])


def test_evidence_is_short_ends_with_the_last_line_and_hides_secrets():
    alerts = {alert["rule_id"]: alert for incident in sample()["incidents"] for alert in incident["alerts"]}
    assert [entry["line"] for entry in alerts["D9"]["evidence"]] == [26, 27, 28, 34]
    assert "Accepted password for ali" in alerts["D9"]["evidence"][-1]["text"]

    target = "/?id=1%20UNION%20SELECT%201&password=hunter2"
    line = f'203.0.113.9 - - [22/Dec/2026:10:00:00 +0500] "GET {target} HTTP/1.1" 200 1 "-" "{"x" * 5000}"'
    evidence = build([line])["incidents"][0]["alerts"][0]["evidence"][0]["text"]
    assert "hunter2" not in evidence
    assert len(evidence) == 300


def test_response_lists_the_planned_actions_with_a_rule_for_each_format():
    actions = sample()["response"]["actions"]

    assert [action["key"] for action in actions] == [
        "block_ip:198.51.100.23", "lock_account:ali", "block_ip:203.0.113.7",
    ]
    assert actions[0]["severity"] == "critical"
    assert actions[0]["rules"]["ufw"].endswith("\nufw insert 1 deny from 198.51.100.23")
    assert actions[0]["rules"].keys() == {"iptables", "ufw", "nginx"}


def test_response_never_blocks_an_internal_address():
    line = '10.0.0.9 - - [22/Dec/2026:10:00:00 +0500] "GET /?id=1%20UNION%20SELECT%201 HTTP/1.1" 200 1 "-" "x"'
    response = build([line])["response"]

    assert response["actions"] == []
    assert "10.0.0.9" in response["notes"][0]


def test_website_explains_every_rule():
    guide = json.loads((ROOT / "web" / "src" / "data" / "rule-guide.json").read_text(encoding="utf-8"))

    assert guide.keys() == {rule.rule_id for rule in default_rules()}


def test_demo_data_of_the_website_is_up_to_date():
    demo = json.loads((ROOT / "web" / "src" / "data" / "demo-overview.json").read_text(encoding="utf-8"))

    # Syslog lines carry no year, so the sample's year changes with the calendar.
    assert [incident["alerts"] for incident in demo["incidents"]][0][0]["rule_id"] == "D1"
    assert demo["incidents"][0]["alerts"][0].keys() == sample()["incidents"][0]["alerts"][0].keys()
    assert demo.keys() == sample().keys()
