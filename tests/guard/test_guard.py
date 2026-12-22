import pathlib
from datetime import datetime

import pytest

from socanalyst.guard import BLOCK_IP, LOCK_ACCOUNT, BlockPlanner, GuardAction, LogWatcher, RuleExporter
from socanalyst.intel import IpReputationChecker, ThreatIntel
from socanalyst.models import Alert, Incident, Severity
from socanalyst.pipeline import TriagePipeline

SAMPLE = pathlib.Path(__file__).resolve().parents[2] / "samples" / "attack_scenario.log"
CHECKER = IpReputationChecker(ThreatIntel({}))


def incident(ip=None, severity=Severity.HIGH, users=(), technique="T1078", incident_id="INC-001"):
    alert = Alert("D9", "Login", severity, technique, ip, (1,), datetime(2026, 12, 22), None, "reason", users)
    return Incident(incident_id, f"{ip}: Initial Access", severity, (ip,) if ip else (), users, ("Initial Access",),
                    (alert,), None, None)


@pytest.fixture(scope="module")
def sample_incidents():
    return TriagePipeline().run_file(str(SAMPLE)).incidents


def test_sample_plan_blocks_both_attackers_and_locks_ali(sample_incidents):
    plan = BlockPlanner(CHECKER).plan(sample_incidents)

    assert [(a.kind, a.target) for a in plan.actions] == [
        (BLOCK_IP, "198.51.100.23"), (LOCK_ACCOUNT, "ali"), (BLOCK_IP, "203.0.113.7"),
    ]


def test_minimum_severity_filters_incidents(sample_incidents):
    plan = BlockPlanner(CHECKER, Severity.CRITICAL).plan(sample_incidents)

    assert {a.target for a in plan.actions} == {"198.51.100.23", "ali"}


def test_internal_and_allowlisted_addresses_are_never_blocked():
    planner = BlockPlanner(CHECKER, allowlist=["203.0.113.9"])

    plan = planner.plan([incident("10.0.0.4"), incident("127.0.0.1"), incident("203.0.113.9")])

    assert plan.actions == ()
    assert len(plan.notes) == 3
    assert "inside your network" in plan.notes[0]
    assert "allowlist" in plan.notes[2]


def test_only_takeover_techniques_lock_accounts():
    targeted = incident("203.0.113.9", users=("root",), technique="T1110")
    taken_over = incident("203.0.113.9", users=("bob",), technique="T1078")

    assert [a.target for a in BlockPlanner(CHECKER).plan([targeted]).actions] == ["203.0.113.9"]
    assert LOCK_ACCOUNT in [a.kind for a in BlockPlanner(CHECKER).plan([taken_over]).actions]


def test_unsafe_usernames_are_not_put_in_commands():
    plan = BlockPlanner(CHECKER).plan([incident(users=("ali;rm -rf /",))])

    assert plan.actions == ()
    assert "lock it by hand" in plan.notes[0]


def test_same_target_is_planned_once():
    plan = BlockPlanner(CHECKER).plan([incident("203.0.113.9"), incident("203.0.113.9", incident_id="INC-002")])

    assert len(plan.actions) == 1


ACTIONS = [GuardAction(BLOCK_IP, "203.0.113.9", "INC-001", "HIGH", "scan\nwith new line"),
           GuardAction(LOCK_ACCOUNT, "bob", "INC-001", "HIGH", "account bob was used")]


@pytest.mark.parametrize("format_name, rule", [
    ("iptables", "iptables -I INPUT -s 203.0.113.9 -j DROP"),
    ("ufw", "ufw insert 1 deny from 203.0.113.9"),
    ("nginx", "deny 203.0.113.9;"),
])
def test_export_formats(format_name, rule):
    text = RuleExporter().export(ACTIONS, format_name)

    assert rule in text
    assert "Nothing here has been applied" in text
    assert "# INC-001 [HIGH] scan with new line" in text


def test_nginx_keeps_account_locks_as_comments():
    assert "# usermod --lock bob" in RuleExporter().export(ACTIONS, "nginx")
    assert "\nusermod --lock bob && pkill -KILL -u bob" in RuleExporter().export(ACTIONS, "iptables")


def test_unknown_format_is_rejected():
    with pytest.raises(ValueError):
        RuleExporter().export(ACTIONS, "windows")


def test_watcher_reports_new_and_escalated_incidents(tmp_path):
    lines = SAMPLE.read_text(encoding="utf-8").splitlines(keepends=True)
    log = tmp_path / "live.log"
    log.write_text("".join(lines[:33]), encoding="utf-8")
    watcher = LogWatcher(str(log))

    first = watcher.poll()
    with log.open("a", encoding="utf-8") as file:
        file.write("".join(lines[33:]))
    second = watcher.poll()

    assert sorted(i.severity.name for i in first) == ["HIGH", "MEDIUM"]
    assert [(i.src_ips, i.severity.name) for i in second] == [(("198.51.100.23",), "CRITICAL")]
    assert watcher.poll() == []


def test_watcher_waits_for_a_complete_line_and_handles_rotation(tmp_path):
    log = tmp_path / "live.log"
    log.write_text("192.0.2.10 - - [22/Dec/2026:10:00:00 +0500] \"GET /?id=1%27%20OR", encoding="utf-8")
    watcher = LogWatcher(str(log))
    assert watcher.poll() == []

    with log.open("a", encoding="utf-8") as file:
        file.write('%201=1-- HTTP/1.1" 200 1 "-" "x"\n')
    assert len(watcher.poll()) == 1

    log.write_text("", encoding="utf-8")
    assert watcher.poll() == []


def test_watch_loop_calls_back_and_stops(tmp_path):
    log = tmp_path / "live.log"
    log.write_text(SAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
    seen, ticks = [], iter([True, True, False])

    LogWatcher(str(log)).watch(seen.append, keep_going=lambda: next(ticks), sleep=lambda _: None)

    assert len(seen) == 1 and len(seen[0]) == 2


def test_missing_file_gives_nothing(tmp_path):
    assert LogWatcher(str(tmp_path / "none.log")).poll() == []


def test_session_writes_only_approved_actions_and_asks_once(tmp_path, sample_incidents):
    from socanalyst.guard import GuardSession

    answers = iter(["y", "n", "yes"])
    asked, said = [], []

    def ask(prompt):
        asked.append(prompt)
        return next(answers)

    session = GuardSession(BlockPlanner(CHECKER), "ufw", str(tmp_path), ask=ask, say=said.append)
    session.review(sample_incidents)
    session.review(sample_incidents)

    rules = (tmp_path / "blocklist.sh").read_text()
    assert len(asked) == 3
    assert "ufw insert 1 deny from 198.51.100.23" in rules
    assert "ufw insert 1 deny from 203.0.113.7" in rules
    assert "usermod" not in rules


def test_session_treats_end_of_input_as_no(tmp_path, sample_incidents):
    from socanalyst.guard import GuardSession

    def ask(prompt):
        raise EOFError

    said = []
    GuardSession(BlockPlanner(CHECKER), "iptables", str(tmp_path), ask=ask, say=said.append).review(sample_incidents)

    assert not (tmp_path / "blocklist.sh").exists()
    assert "No action approved; nothing written." in said[-1]
