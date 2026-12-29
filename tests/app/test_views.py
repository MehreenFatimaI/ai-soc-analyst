import pathlib

import pytest

from socanalyst.app.report import MarkdownReport
from socanalyst.app.views import TriageView, escape_markdown, line_span, safe_markdown
from socanalyst.pipeline import TriagePipeline
from socanalyst.privacy import Redactor

SAMPLE = pathlib.Path(__file__).resolve().parents[2] / "samples" / "attack_scenario.log"


@pytest.fixture(scope="module")
def result():
    return TriagePipeline().run_file(str(SAMPLE))


@pytest.fixture
def view(result):
    return TriageView(result, Redactor())


def test_summary_counts_the_scenario(view):
    summary = view.summary()

    assert (summary.events, summary.skipped_lines, summary.alerts, summary.incidents, summary.critical) == (
        38, 0, 9, 2, 1,
    )


def test_incident_rows_show_source_and_stages(view):
    first = view.incident_rows()[0]

    assert first["Severity"] == "🔴 Critical"
    assert first["Source"] == "198.51.100.23"
    assert first["Attack stages"].startswith("Credential Access → Initial Access")


def test_tactic_counts_follow_kill_chain_order(view):
    counts = view.tactic_counts()

    assert list(counts) == ["Reconnaissance", "Credential Access", "Initial Access", "Privilege Escalation",
                            "Persistence"]
    assert sum(counts.values()) == 9


def test_alert_rows_show_line_ranges(result, view):
    rows = view.alert_rows(result.incidents[0])

    assert rows[0]["Rule"] == "D1"
    assert rows[0]["Lines"] == "26-33"


def test_event_rows_mark_suspicious_lines(view):
    rows = view.event_rows()

    assert len(rows) == 38
    assert (rows[0]["Finding"], rows[2]["Finding"]) == ("Normal", "Suspicious")
    assert rows[-1]["Activity"] == "Successful login"
    assert len(view.event_rows(limit=5)) == 5


def test_timeline_counts_every_line_in_few_bars(view):
    bars = view.timeline(max_bars=10)

    assert sum(bar["Lines"] for bar in bars) == 38
    assert len({bar["Start"] for bar in bars}) <= 10


def test_top_sources_keeps_the_busiest_addresses(view):
    assert {row["Source IP"] for row in view.top_sources(limit=2)} == {"203.0.113.7", "198.51.100.23"}


def test_event_rows_redact_secrets():
    secret = "ghp_" + "B" * 36
    line = f'192.0.2.10 - - [22/Dec/2026:10:00:00 +0500] "GET /x?token={secret} HTTP/1.1" 200 1 "-" "Mozilla/5.0"'

    rows = TriageView(TriagePipeline().run_lines([line]), Redactor()).event_rows()

    assert secret not in rows[0]["Details"]


def test_evidence_redacts_secrets(result):
    secret = "ghp_" + "B" * 36
    request = f"GET /x?token={secret}&id=1%27%20OR%201=1-- HTTP/1.1"
    line = f'203.0.113.7 - - [22/Dec/2026:10:00:00 +0500] "{request}" 200 1 "-" "sqlmap/1.8"'
    triage = TriagePipeline().run_lines([line])

    evidence = TriageView(triage, Redactor()).evidence(triage.incidents[0])

    assert secret not in evidence
    assert evidence.startswith("    1 | 203.0.113.7")


def test_evidence_is_cut_after_the_limit(result):
    evidence = TriageView(result, Redactor(), max_evidence_lines=3).evidence(result.incidents[1])

    assert evidence.splitlines()[-1].startswith("... ")
    assert len(evidence.splitlines()) == 4


def test_escape_markdown_stops_links_and_formatting():
    assert escape_markdown("[click](http://evil) **bold**") == r"\[click\]\(http://evil\) \*\*bold\*\*"


def test_line_span():
    assert (line_span((4,)), line_span((4, 5, 9))) == ("4", "4-9")


def test_report_lists_incidents_without_ai(result):
    text = MarkdownReport().build("attack_scenario.log", result, {})

    assert text.startswith("# Incident report")
    assert "## INC-002 [CRITICAL] 198.51.100.23" in text
    assert "- D9 Login succeeded after brute force (T1078), lines 26-34" in text
    assert text.count("_Not analysed by AI._") == 2


def test_safe_markdown_keeps_formatting_but_no_links():
    text = safe_markdown("**IP** `203.0.113.7`\n- [x](http://evil.test) ![i](a.png) <b>hi</b>")

    assert text.startswith("**IP** `203.0.113.7`  \n- ")
    assert r"\[x\]\(http:/" in text
    assert "http://" not in text
    assert r"\!\[i\]" in text
    assert r"\<b\>" in text
