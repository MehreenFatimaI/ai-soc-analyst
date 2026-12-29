import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta

from socanalyst.correlation.tactics import TACTIC_ORDER, tactic_of
from socanalyst.models import Action, Incident, Severity
from socanalyst.pipeline import TriageResult
from socanalyst.privacy import Redactor

SEVERITY_ICONS = {Severity.CRITICAL: "🔴", Severity.HIGH: "🟠", Severity.MEDIUM: "🟡", Severity.LOW: "🔵"}

ACTIVITY = {
    Action.WEB_REQUEST: "Web request",
    Action.LOGIN_FAILED: "Failed login",
    Action.LOGIN_SUCCESS: "Successful login",
    Action.INVALID_USER: "Unknown user",
    Action.SUDO: "Admin command (sudo)",
    Action.OTHER: "Other",
}
SUSPICIOUS = "Suspicious"
NORMAL = "Normal"
TIME_STEPS = [timedelta(minutes=m) for m in (1, 5, 15, 60, 360, 1440, 10080, 43200)]

_MARKDOWN_SPECIAL = re.compile(r"([\\`*_{}\[\]()#+\-.!|<>~$])")


def escape_markdown(text: str) -> str:
    """Log text is written by outsiders, so it is shown literally and never as links or formatting."""
    return _MARKDOWN_SPECIAL.sub(r"\\\1", text)


_LINK_PARTS = re.compile(r"([\\\[\]()<>!$])")


def safe_markdown(text: str) -> str:
    """Keeps lists, bold and code, but log text inside can never become a link, image or HTML."""
    text = _LINK_PARTS.sub(r"\\\1", text).replace("://", ":/\u200b/")
    return text.replace("\n", "  \n")


def line_span(numbers: tuple[int, ...]) -> str:
    return str(numbers[0]) if numbers[0] == numbers[-1] else f"{numbers[0]}-{numbers[-1]}"


def severity_label(severity: Severity) -> str:
    return f"{SEVERITY_ICONS[severity]} {severity.name.title()}"


@dataclass(frozen=True)
class Summary:
    events: int
    skipped_lines: int
    alerts: int
    incidents: int
    critical: int


class TriageView:
    """Turns a triage result into the rows, counts and text the dashboard shows."""

    def __init__(self, result: TriageResult, redactor: Redactor, max_evidence_lines: int = 200) -> None:
        self._result = result
        self._redactor = redactor
        self._max_evidence_lines = max_evidence_lines
        self._suspicious = {number for alert in result.alerts for number in alert.line_numbers}
        self._raw_lines = {event.line_number: event.raw for event in result.events}

    def summary(self) -> Summary:
        incidents = self._result.incidents
        return Summary(
            events=len(self._result.events),
            skipped_lines=len(self._result.skipped_lines),
            alerts=len(self._result.alerts),
            incidents=len(incidents),
            critical=sum(1 for incident in incidents if incident.severity == Severity.CRITICAL),
        )

    def time_range(self) -> tuple[datetime, datetime] | None:
        times = self._times()
        return (min(times), max(times)) if times else None

    def event_rows(self, limit: int = 2000) -> list[dict]:
        return [
            {
                "Line": event.line_number,
                "Finding": self._finding(event.line_number),
                "Time": event.timestamp.replace(tzinfo=None) if event.timestamp else None,
                "Activity": ACTIVITY.get(event.action, event.action),
                "Source IP": event.src_ip or "",
                "User": event.user or "",
                "Status": event.status,
                "Details": self._redactor.redact(event.target),
            }
            for event in self._result.events[:limit]
        ]

    def time_step(self, max_bars: int = 40) -> timedelta:
        """The smallest step that keeps a chart of the whole log readable."""
        times = self._times()
        span = max(times) - min(times) if times else timedelta(0)
        return next((step for step in TIME_STEPS if span / step <= max_bars), TIME_STEPS[-1])

    def timeline(self, max_bars: int = 40) -> list[dict]:
        """Log lines per time step."""
        times = self._times()
        if not times:
            return []
        start = min(times).replace(second=0, microsecond=0)
        step = self.time_step(max_bars)
        counts = Counter(
            (start + (event.timestamp.replace(tzinfo=None) - start) // step * step, self._finding(event.line_number))
            for event in self._result.events if event.timestamp
        )
        return [
            {"Start": bar.isoformat(), "Finding": finding, "Lines": count}
            for (bar, finding), count in sorted(counts.items())
        ]

    def top_sources(self, limit: int = 8) -> list[dict]:
        totals = Counter(event.src_ip for event in self._result.events if event.src_ip)
        top = {ip for ip, _ in totals.most_common(limit)}
        counts = Counter(
            (event.src_ip, self._finding(event.line_number)) for event in self._result.events if event.src_ip in top
        )
        return [{"Source IP": ip, "Finding": finding, "Lines": count} for (ip, finding), count in counts.items()]

    def _finding(self, line_number: int) -> str:
        return SUSPICIOUS if line_number in self._suspicious else NORMAL

    def _times(self) -> list[datetime]:
        return [event.timestamp.replace(tzinfo=None) for event in self._result.events if event.timestamp]

    def incident_rows(self) -> list[dict]:
        return [
            {
                "ID": incident.incident_id,
                "Severity": severity_label(incident.severity),
                "Source": ", ".join(incident.src_ips) or "user " + ", ".join(incident.users or ("unknown",)),
                "Attack stages": " → ".join(incident.tactics),
                "Alerts": len(incident.alerts),
            }
            for incident in self._result.incidents
        ]

    def tactic_counts(self) -> dict[str, int]:
        counts = Counter(tactic_of(alert.technique) for alert in self._result.alerts)
        return {tactic: counts[tactic] for tactic in TACTIC_ORDER if counts[tactic]}

    @staticmethod
    def alert_rows(incident: Incident) -> list[dict]:
        return [
            {
                "Rule": alert.rule_id,
                "Alert": alert.title,
                "Severity": severity_label(alert.severity),
                "Technique": alert.technique,
                "Stage": tactic_of(alert.technique),
                "Lines": line_span(alert.line_numbers),
                "Why": alert.reason,
            }
            for alert in incident.alerts
        ]

    def evidence(self, incident: Incident) -> str:
        numbers = sorted({number for alert in incident.alerts for number in alert.line_numbers})
        shown = numbers[: self._max_evidence_lines]
        lines = [f"{n:>5} | {self._redactor.redact(self._raw_lines[n])}" for n in shown if n in self._raw_lines]
        if len(numbers) > len(shown):
            lines.append(f"... {len(numbers) - len(shown)} more lines")
        return "\n".join(lines)
