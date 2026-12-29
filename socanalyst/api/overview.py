from collections import Counter
from collections.abc import Sequence
from datetime import datetime

from socanalyst.app.views import SUSPICIOUS, TriageView, line_span
from socanalyst.correlation import tactic_of
from socanalyst.detection import default_rules
from socanalyst.guard import FORMATS, BlockPlanner, RuleExporter
from socanalyst.intel import IpReputationChecker, ThreatIntel
from socanalyst.models import Alert, Incident, LogEvent
from socanalyst.pipeline import TriageResult
from socanalyst.privacy import Redactor

MAX_BARS = 400
MAX_EVIDENCE_LINES = 4
MAX_EVIDENCE_LENGTH = 300


class OverviewBuilder:
    """Turns a triage result into the JSON-ready data behind the web overview page."""

    def __init__(self, redactor: Redactor) -> None:
        self._redactor = redactor
        self._planner = BlockPlanner(IpReputationChecker(ThreatIntel({})))
        self._exporter = RuleExporter()

    def build(self, file_name: str, result: TriageResult) -> dict:
        view = TriageView(result, self._redactor)
        period = view.time_range()
        sources = Counter(event.source for event in result.events)
        event_of_line = {event.line_number: event for event in result.events}
        return {
            "file_name": file_name,
            "lines_read": len(result.events),
            "lines_unreadable": len(result.skipped_lines),
            "log_sources": dict(sources),
            "rules_triggered": len({alert.rule_id for alert in result.alerts}),
            "rules_total": len(default_rules()),
            "alert_count": len(result.alerts),
            "period": {"start": self._time(period[0]), "end": self._time(period[1])} if period else None,
            "timeline": self._timeline(view),
            "tactics": [{"tactic": tactic, "alerts": count} for tactic, count in view.tactic_counts().items()],
            "incidents": [self._incident(incident, event_of_line) for incident in result.incidents],
            "response": self._response(result.incidents),
        }

    def _response(self, incidents: Sequence[Incident]) -> dict:
        """Suggested actions for a person to approve, with the rule for each format. Nothing is applied."""
        plan = self._planner.plan(incidents)
        return {
            "actions": [
                {
                    "key": action.key,
                    "kind": action.kind,
                    "target": action.target,
                    "incident_id": action.incident_id,
                    "severity": action.severity.lower(),
                    "reason": self._redactor.redact(action.reason),
                    "rules": {name: self._redactor.redact(self._exporter.entry(action, name)) for name in FORMATS},
                }
                for action in plan.actions
            ],
            "notes": [self._redactor.redact(note) for note in plan.notes],
        }

    def _timeline(self, view: TriageView) -> list[dict]:
        """One entry per time step. Quiet steps are included unless the log spans too many of them."""
        rows = view.timeline()
        if not rows:
            return []
        counts: dict[str, dict[str, int]] = {}
        for row in rows:
            counts.setdefault(row["Start"], {})[row["Finding"]] = row["Lines"]
        step = view.time_step()
        bar, last = (datetime.fromisoformat(rows[i]["Start"]) for i in (0, -1))
        if (last - bar) / step > MAX_BARS:
            return [self._bar(start, found) for start, found in counts.items()][-MAX_BARS:]
        bars = []
        while bar <= last:
            bars.append(self._bar(bar.isoformat(), counts.get(bar.isoformat(), {})))
            bar += step
        return bars

    @staticmethod
    def _bar(start: str, found: dict[str, int]) -> dict:
        suspicious = found.get(SUSPICIOUS, 0)
        return {"start": start, "normal": sum(found.values()) - suspicious, "suspicious": suspicious}

    def _incident(self, incident: Incident, event_of_line: dict[int, LogEvent]) -> dict:
        return {
            "id": incident.incident_id,
            "severity": incident.severity.name.lower(),
            "src_ips": list(incident.src_ips),
            "users": list(incident.users),
            "tactics": list(incident.tactics),
            "first_seen": self._time(incident.first_seen),
            "last_seen": self._time(incident.last_seen),
            "alerts": [self._alert(alert, event_of_line) for alert in incident.alerts],
        }

    def _alert(self, alert: Alert, event_of_line: dict[int, LogEvent]) -> dict:
        return {
            "rule_id": alert.rule_id,
            "title": alert.title,
            "severity": alert.severity.name.lower(),
            "technique": alert.technique,
            "tactic": tactic_of(alert.technique),
            "log_source": event_of_line[alert.line_numbers[0]].source,
            "src_ip": alert.src_ip,
            "users": list(alert.users),
            "lines": line_span(alert.line_numbers),
            "reason": self._redactor.redact(alert.reason),
            "evidence": self._evidence(alert.line_numbers, event_of_line),
            "first_seen": self._time(alert.first_seen),
        }

    def _evidence(self, numbers: tuple[int, ...], event_of_line: dict[int, LogEvent]) -> list[dict]:
        """The first lines and the last one, because the last line often shows how an attack ended."""
        if len(numbers) > MAX_EVIDENCE_LINES:
            numbers = (*numbers[: MAX_EVIDENCE_LINES - 1], numbers[-1])
        return [
            {"line": number, "text": self._redactor.redact(event_of_line[number].raw)[:MAX_EVIDENCE_LENGTH]}
            for number in numbers
        ]

    @staticmethod
    def _time(value: datetime | None) -> str | None:
        """Clock time as written in the log; one log can mix lines with and without a UTC offset."""
        return value.replace(tzinfo=None).isoformat() if value else None
