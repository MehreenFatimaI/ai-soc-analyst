from abc import ABC, abstractmethod
from collections.abc import Sequence
from datetime import datetime

from socanalyst.models import Alert, LogEvent, Severity


def comparable_times(times: Sequence[datetime]) -> list[datetime]:
    """Syslog times carry no UTC offset but ISO times do. When both occur, compare them by local clock time."""
    if len({time.tzinfo is None for time in times}) > 1:
        return [time.replace(tzinfo=None) for time in times]
    return list(times)


class DetectionRule(ABC):
    """A detection rule reads all events of a log and returns the alerts it finds."""

    rule_id: str
    title: str
    severity: Severity
    technique: str

    @abstractmethod
    def detect(self, events: Sequence[LogEvent]) -> list[Alert]: ...

    def _alert(self, events: Sequence[LogEvent], reason: str) -> Alert:
        times = comparable_times([event.timestamp for event in events if event.timestamp])
        return Alert(
            rule_id=self.rule_id,
            title=self.title,
            severity=self.severity,
            technique=self.technique,
            src_ip=events[0].src_ip,
            line_numbers=tuple(event.line_number for event in events),
            first_seen=min(times, default=None),
            last_seen=max(times, default=None),
            reason=reason,
            users=tuple(sorted({event.user for event in events if event.user})),
        )


class EventRule(DetectionRule):
    """A rule that judges each line on its own. Matches from one source IP are merged into one alert."""

    reason: str

    @abstractmethod
    def matches(self, event: LogEvent) -> bool: ...

    def detect(self, events: Sequence[LogEvent]) -> list[Alert]:
        groups: dict[str | None, list[LogEvent]] = {}
        for event in events:
            if self.matches(event):
                groups.setdefault(event.src_ip, []).append(event)
        return [self._alert(group, self._describe(ip, group)) for ip, group in groups.items()]

    def _describe(self, ip: str | None, group: list[LogEvent]) -> str:
        users = sorted({event.user for event in group if event.user})
        source = ip or (f"user {', '.join(users)}" if users else "an unknown source")
        return f"{self.reason}: {len(group)} line(s) from {source}"
