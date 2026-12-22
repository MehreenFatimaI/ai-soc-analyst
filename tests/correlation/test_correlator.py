import pathlib
from datetime import datetime

from socanalyst.correlation import Correlator
from socanalyst.detection import DetectionEngine
from socanalyst.models import Alert, Severity
from socanalyst.parsers import AuthLogParser, LogReader, WebAccessParser

SAMPLES = pathlib.Path(__file__).resolve().parents[2] / "samples"


def alert(rule_id: str, technique: str, lines: tuple[int, ...], ip: str | None = None, users=(),
          severity: Severity = Severity.MEDIUM) -> Alert:
    stamp = datetime(2026, 12, 22, 10, 0, lines[0] % 60)
    return Alert(rule_id, f"title {rule_id}", severity, technique, ip, lines, stamp, stamp, "reason", tuple(users))


def test_alerts_from_the_same_ip_form_one_incident():
    alerts = [alert("D7", "T1595.002", (1, 2), ip="203.0.113.7"), alert("D2", "T1190", (5,), ip="203.0.113.7",
                                                                        severity=Severity.HIGH)]

    incidents = Correlator().run(alerts)

    assert len(incidents) == 1
    assert incidents[0].src_ips == ("203.0.113.7",)
    assert incidents[0].tactics == ("Reconnaissance", "Initial Access")
    assert incidents[0].severity == Severity.HIGH
    assert incidents[0].title == "203.0.113.7: Reconnaissance -> Initial Access"


def test_different_ips_stay_separate():
    alerts = [alert("D2", "T1190", (1,), ip="203.0.113.7"), alert("D1", "T1110", (2,), ip="198.51.100.23")]

    assert len(Correlator().run(alerts)) == 2


def test_sudo_alert_joins_the_suspicious_login_of_the_same_user():
    alerts = [
        alert("D1", "T1110", (1, 2, 3), ip="198.51.100.23", users=("ali", "root")),
        alert("D9", "T1078", (1, 2, 3, 4), ip="198.51.100.23", users=("ali",), severity=Severity.HIGH),
        alert("D10", "T1548.003", (6,), users=("ali",)),
        alert("D11", "T1136.001", (7,), users=("ali",), severity=Severity.HIGH),
    ]

    incidents = Correlator().run(alerts)

    assert len(incidents) == 1
    incident = incidents[0]
    assert incident.severity == Severity.CRITICAL
    assert incident.tactics == ("Credential Access", "Initial Access", "Privilege Escalation", "Persistence")
    assert incident.users == ("ali", "root")


def test_sudo_by_another_user_is_not_joined():
    alerts = [
        alert("D9", "T1078", (1, 2), ip="198.51.100.23", users=("ali",), severity=Severity.HIGH),
        alert("D10", "T1548.003", (5,), users=("deploy",)),
    ]

    incidents = Correlator().run(alerts)

    assert len(incidents) == 2
    assert incidents[1].title == "user deploy: Privilege Escalation"


def test_sudo_before_the_login_is_not_joined():
    alerts = [
        alert("D10", "T1548.003", (1,), users=("ali",)),
        alert("D9", "T1078", (3, 4), ip="198.51.100.23", users=("ali",), severity=Severity.HIGH),
    ]

    assert len(Correlator().run(alerts)) == 2


def test_failed_login_targets_do_not_link_sudo_alerts():
    alerts = [
        alert("D1", "T1110", (1, 2), ip="198.51.100.23", users=("root",)),
        alert("D10", "T1548.003", (5,), users=("root",)),
    ]

    assert len(Correlator().run(alerts)) == 2


def test_incidents_are_sorted_by_severity_and_numbered_by_log_order():
    alerts = [
        alert("D7", "T1595.002", (1,), ip="192.0.2.99"),
        alert("D2", "T1190", (5,), ip="203.0.113.7", severity=Severity.HIGH),
    ]

    incidents = Correlator().run(alerts)

    assert [(i.incident_id, i.severity) for i in incidents] == [
        ("INC-002", Severity.HIGH),
        ("INC-001", Severity.MEDIUM),
    ]


def test_no_alerts_gives_no_incidents():
    assert Correlator().run([]) == []


def test_attack_scenario_becomes_two_incidents():
    reader = LogReader([WebAccessParser(), AuthLogParser(year=2026)])
    alerts = DetectionEngine().run(reader.read_file(str(SAMPLES / "attack_scenario.log")).events)

    incidents = Correlator().run(alerts)

    assert [(i.src_ips, i.severity) for i in incidents] == [
        (("198.51.100.23",), Severity.CRITICAL),
        (("203.0.113.7",), Severity.HIGH),
    ]
    assert {a.rule_id for a in incidents[0].alerts} == {"D1", "D9", "D10", "D11"}
    assert {a.rule_id for a in incidents[1].alerts} == {"D2", "D3", "D6", "D7", "D8"}
