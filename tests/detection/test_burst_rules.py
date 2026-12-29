from socanalyst.detection.burst_rules import BruteForce, LoginAfterBruteForce, WebScanning
from socanalyst.models import Action, Severity
from tests.detection.events import auth, failed_logins, web


def test_brute_force_fires_at_threshold():
    alerts = BruteForce(threshold=5).detect(failed_logins(5))

    assert len(alerts) == 1
    assert alerts[0].line_numbers == (1, 2, 3, 4, 5)
    assert alerts[0].reason == "5 failed logins from 198.51.100.23 against root"
    assert alerts[0].first_seen < alerts[0].last_seen


def test_brute_force_needs_threshold():
    assert BruteForce(threshold=5).detect(failed_logins(4)) == []


def test_slow_failures_are_not_a_burst():
    slow = failed_logins(6, every_seconds=15 * 60)

    assert BruteForce(threshold=5).detect(slow) == []


def test_brute_force_counts_each_ip_separately():
    events = failed_logins(3, ip="198.51.100.1") + failed_logins(3, ip="198.51.100.2", start_line=10)

    assert BruteForce(threshold=5).detect(events) == []


def test_invalid_users_and_web_401_count_as_failures():
    events = [auth(i, Action.INVALID_USER, user=f"user{i}") for i in range(1, 4)]
    events += [web(10 + i, "POST /login HTTP/1.1", status=401, ip="198.51.100.23") for i in range(5)]

    alerts = BruteForce(threshold=3).detect(events)

    assert [alert.line_numbers for alert in alerts] == [(1, 2, 3), (10, 11, 12, 13, 14)]


def test_web_scanning():
    events = [web(i, f"GET /admin{i} HTTP/1.1", status=404, seconds=i) for i in range(1, 21)]

    alerts = WebScanning(threshold=20).detect(events)

    assert len(alerts) == 1
    assert alerts[0].technique == "T1595.003"


def test_a_few_missing_pages_are_normal():
    events = [web(i, "GET /favicon.ico HTTP/1.1", status=404, seconds=i) for i in range(1, 4)]

    assert WebScanning(threshold=20).detect(events) == []


def test_login_after_brute_force_is_high():
    events = failed_logins(5) + [auth(6, Action.LOGIN_SUCCESS, user="ali", seconds=30)]

    alerts = LoginAfterBruteForce(threshold=5).detect(events)

    assert len(alerts) == 1
    assert alerts[0].severity == Severity.HIGH
    assert alerts[0].line_numbers == (1, 2, 3, 4, 5, 6)
    assert alerts[0].reason == "Login as ali from 198.51.100.23 succeeded after 5 failed attempts"


def test_normal_login_after_one_typo_is_fine():
    events = failed_logins(1) + [auth(2, Action.LOGIN_SUCCESS, user="ali", seconds=10)]

    assert LoginAfterBruteForce(threshold=5).detect(events) == []


def test_success_from_another_ip_is_not_linked():
    events = failed_logins(5) + [auth(6, Action.LOGIN_SUCCESS, user="ali", ip="10.0.0.4", seconds=30)]

    assert LoginAfterBruteForce(threshold=5).detect(events) == []


def test_old_failures_outside_the_window_are_ignored():
    events = failed_logins(5) + [auth(6, Action.LOGIN_SUCCESS, user="ali", seconds=2 * 3600)]

    assert LoginAfterBruteForce(threshold=5).detect(events) == []


def invalid_user_attempts(count: int):
    """Each attempt as sshd logs it: an "Invalid user" line followed by a "Failed password" line."""
    return [
        auth(2 * i + offset, action, user="bob", seconds=i)
        for i in range(count)
        for offset, action in ((1, Action.INVALID_USER), (2, Action.LOGIN_FAILED))
    ]


def test_an_attempt_logged_on_two_lines_counts_once():
    assert BruteForce(threshold=5).detect(invalid_user_attempts(4)) == []

    alerts = BruteForce(threshold=5).detect(invalid_user_attempts(5))

    assert alerts[0].reason == "5 failed logins from 198.51.100.23 against bob"
    assert alerts[0].line_numbers == tuple(range(1, 11))


def test_every_password_tried_for_an_invalid_user_counts():
    events = [auth(1, Action.INVALID_USER, user="bob")]
    events += [auth(i, Action.LOGIN_FAILED, user="bob", seconds=i) for i in range(2, 7)]

    assert len(BruteForce(threshold=5).detect(events)) == 1
    assert BruteForce(threshold=6).detect(events) == []


def test_login_after_brute_force_counts_two_line_attempts_once():
    login = auth(20, Action.LOGIN_SUCCESS, user="ali", seconds=30)

    assert LoginAfterBruteForce(threshold=5).detect([*invalid_user_attempts(4), login]) == []
    assert "after 5 failed attempts" in LoginAfterBruteForce(threshold=5).detect(
        [*invalid_user_attempts(5), login])[0].reason
