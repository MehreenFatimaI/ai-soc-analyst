from abc import abstractmethod
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import replace
from datetime import timedelta

from socanalyst.detection.base import DetectionRule, comparable_times
from socanalyst.models import Action, Alert, LogEvent, Severity


def group_by_source_ip(events: Sequence[LogEvent], keep: Callable[[LogEvent], bool]) -> list[list[LogEvent]]:
    """Group kept events by (log source, IP). Sources stay apart because their timestamps are not comparable."""
    groups: dict[tuple[str, str], list[LogEvent]] = {}
    for event in events:
        if event.src_ip and keep(event):
            groups.setdefault((event.source, event.src_ip), []).append(event)
    return list(groups.values())


def split_into_bursts(events: list[LogEvent], max_gap: timedelta) -> list[list[LogEvent]]:
    """Split events wherever the time between two neighbours is larger than max_gap."""
    bursts: list[list[LogEvent]] = []
    for event in events:
        if bursts and _gap(bursts[-1][-1], event) <= max_gap:
            bursts[-1].append(event)
        else:
            bursts.append([event])
    return bursts


def _gap(earlier: LogEvent, later: LogEvent) -> timedelta:
    if earlier.timestamp is None or later.timestamp is None:
        return timedelta(0)
    start, end = comparable_times([earlier.timestamp, later.timestamp])
    return end - start


def is_failed_login(event: LogEvent) -> bool:
    return event.action in (Action.LOGIN_FAILED, Action.INVALID_USER) or event.status == 401


def count_failed_logins(events: Sequence[LogEvent]) -> int:
    """sshd can log one attempt twice, as "Invalid user" and then "Failed password", so each such pair counts once."""
    unmatched: Counter[tuple[str | None, str | None]] = Counter()
    count = 0
    for event in events:
        attempt = (event.src_ip, event.user)
        if event.action == Action.LOGIN_FAILED and unmatched[attempt]:
            unmatched[attempt] -= 1
            continue
        if event.action == Action.INVALID_USER:
            unmatched[attempt] += 1
        count += 1
    return count


class BurstRule(DetectionRule):
    """Fires when at least `threshold` matching events from one IP arrive with no more than `max_gap` between them."""

    def __init__(self, threshold: int, max_gap: timedelta) -> None:
        self._threshold = threshold
        self._max_gap = max_gap

    def detect(self, events: Sequence[LogEvent]) -> list[Alert]:
        alerts = []
        for group in group_by_source_ip(events, self._keep):
            for burst in split_into_bursts(group, self._max_gap):
                if self._count(burst) >= self._threshold:
                    alerts.append(self._alert(burst, self._describe(burst)))
        return alerts

    def _count(self, burst: list[LogEvent]) -> int:
        return len(burst)

    @abstractmethod
    def _keep(self, event: LogEvent) -> bool: ...

    @abstractmethod
    def _describe(self, burst: list[LogEvent]) -> str: ...


class BruteForce(BurstRule):
    rule_id, title, severity, technique = "D1", "Brute-force login attempt", Severity.MEDIUM, "T1110"

    def __init__(self, threshold: int = 5, max_gap: timedelta = timedelta(minutes=10)) -> None:
        super().__init__(threshold, max_gap)

    def _keep(self, event: LogEvent) -> bool:
        return is_failed_login(event)

    def _count(self, burst: list[LogEvent]) -> int:
        return count_failed_logins(burst)

    def _describe(self, burst: list[LogEvent]) -> str:
        users = ", ".join(user for user, _ in Counter(e.user for e in burst if e.user).most_common(3))
        targets = f" against {users}" if users else ""
        return f"{self._count(burst)} failed logins from {burst[0].src_ip}{targets}"


class WebScanning(BurstRule):
    rule_id, title, severity, technique = "D8", "Web directory scanning", Severity.MEDIUM, "T1595.003"

    def __init__(self, threshold: int = 20, max_gap: timedelta = timedelta(minutes=2)) -> None:
        super().__init__(threshold, max_gap)

    def _keep(self, event: LogEvent) -> bool:
        return event.source == "web" and event.status in (400, 403, 404, 405)

    def _describe(self, burst: list[LogEvent]) -> str:
        return f"{len(burst)} requests for missing or forbidden pages from {burst[0].src_ip} in a short time"


class LoginAfterBruteForce(DetectionRule):
    """A successful login from an IP that just failed many times: the password was probably guessed."""

    rule_id, title, severity, technique = "D9", "Login succeeded after brute force", Severity.HIGH, "T1078"

    def __init__(self, threshold: int = 5, window: timedelta = timedelta(minutes=30)) -> None:
        self._threshold = threshold
        self._window = window

    def detect(self, events: Sequence[LogEvent]) -> list[Alert]:
        alerts = []
        for group in group_by_source_ip(events, self._is_login_attempt):
            failures: list[LogEvent] = []
            for event in group:
                if event.action != Action.LOGIN_SUCCESS:
                    failures.append(event)
                    continue
                recent = [f for f in failures if _gap(f, event) <= self._window]
                count = count_failed_logins(recent)
                if count >= self._threshold:
                    reason = f"Login as {event.user} from {event.src_ip} succeeded after {count} failed attempts"
                    alert = self._alert([*recent, event], reason)
                    alerts.append(replace(alert, users=(event.user,) if event.user else ()))
                failures = []
        return alerts

    @staticmethod
    def _is_login_attempt(event: LogEvent) -> bool:
        return is_failed_login(event) or event.action == Action.LOGIN_SUCCESS
