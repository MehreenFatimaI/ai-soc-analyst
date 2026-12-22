import re
from collections import Counter
from dataclasses import dataclass

from socanalyst.correlation.tactics import TACTIC_ORDER, tactic_of
from socanalyst.models import Incident, Severity
from socanalyst.pipeline import TriageResult
from socanalyst.privacy import Redactor

SEVERITY_ICONS = {Severity.CRITICAL: "🔴", Severity.HIGH: "🟠", Severity.MEDIUM: "🟡", Severity.LOW: "🔵"}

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
