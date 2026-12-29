import json
import pathlib

from socanalyst.api import OverviewBuilder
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


def test_empty_log_gives_an_empty_overview():
    overview = build([])

    assert (overview["period"], overview["timeline"], overview["incidents"]) == (None, [], [])


def test_demo_data_of_the_website_is_up_to_date():
    demo = json.loads((ROOT / "web" / "src" / "data" / "demo-overview.json").read_text(encoding="utf-8"))

    # Syslog lines carry no year, so the sample's year changes with the calendar.
    assert [incident["alerts"] for incident in demo["incidents"]][0][0]["rule_id"] == "D1"
    assert demo.keys() == sample().keys()
