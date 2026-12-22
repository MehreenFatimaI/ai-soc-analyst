import pathlib

import pytest

from socanalyst.chat import LogTools
from socanalyst.pipeline import TriagePipeline
from socanalyst.privacy import Redactor

SAMPLE = pathlib.Path(__file__).resolve().parents[2] / "samples" / "attack_scenario.log"


@pytest.fixture(scope="module")
def tools():
    return LogTools(TriagePipeline().run_file(str(SAMPLE)), Redactor())


def test_overview_counts_the_log(tools):
    overview = tools.overview()

    assert (overview["events"], overview["alerts"], overview["incidents"]) == (38, 9, 2)
    assert set(overview["sources"]) == {"web", "auth"}


def test_list_incidents_is_most_severe_first(tools):
    incidents = tools.list_incidents()

    assert [i["id"] for i in incidents] == ["INC-002", "INC-001"]
    assert incidents[0]["severity"] == "critical"


def test_get_incident_lists_alerts_with_lines(tools):
    incident = tools.get_incident(" inc-002 ")

    assert [a["rule"] for a in incident["alerts"]] == ["D1", "D9", "D10", "D11"]
    assert incident["alerts"][0]["lines"] == "26-33"


def test_unknown_incident_returns_an_error(tools):
    assert "No incident INC-999" in tools.get_incident("INC-999")["error"]


def test_search_combines_filters(tools):
    found = tools.search_events(ip="198.51.100.23", action="login_failed")

    assert found["matches"] == 8
    assert found["lines"][0].startswith("line 26: ")


def test_search_by_text_and_status(tools):
    assert tools.search_events(text="SQLMAP")["matches"] == 3
    assert tools.search_events(ip="203.0.113.7", status=404)["matches"] > 0


def test_top_values(tools):
    top = tools.top_values("src_ip", limit=1)

    assert top == {"203.0.113.7": 23}


def test_top_values_rejects_unknown_field(tools):
    assert "Unknown field" in tools.top_values("password")["error"]


def test_get_lines_is_capped(tools):
    lines = tools.get_lines(1, 100)

    assert len(lines) == LogTools.MAX_LINES
    assert lines[0].startswith("line 1: ")


def test_lines_are_redacted():
    secret = "ghp_" + "C" * 36
    line = f'203.0.113.7 - - [22/Dec/2026:10:00:00 +0500] "GET /?token={secret} HTTP/1.1" 200 1 "-" "curl/8.0"'
    tools = LogTools(TriagePipeline().run_lines([line]), Redactor())

    assert secret not in tools.get_lines(1, 1)[0]
    assert secret not in tools.search_events(text="token")["lines"][0]


def test_functions_are_all_documented(tools):
    assert all(function.__doc__ for function in tools.functions())


def test_check_ip_uses_the_blocklists(tmp_path):
    from socanalyst.intel import IpReputationChecker, ThreatIntel

    (tmp_path / "scanners.txt").write_text("203.0.113.7\n")
    result = TriagePipeline().run_file(str(SAMPLE))
    tools = LogTools(result, Redactor(), IpReputationChecker(ThreatIntel.load(str(tmp_path))))

    assert tools.check_ip("203.0.113.7") == {"ip": "203.0.113.7", "category": "documentation",
                                             "blocklists": ["scanners"], "events_in_log": 23}
