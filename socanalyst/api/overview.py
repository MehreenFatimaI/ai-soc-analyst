from collections import Counter
from datetime import datetime

from socanalyst.app.views import SUSPICIOUS, TriageView, line_span
from socanalyst.correlation import tactic_of
from socanalyst.detection import default_rules
from socanalyst.models import Alert, Incident
from socanalyst.pipeline import TriageResult
from socanalyst.privacy import Redactor


class OverviewBuilder:
    """Turns a triage result into the JSON-ready data behind the web overview page."""

    def __init__(self, redactor: Redactor) -> None:
        self._redactor = redactor

    def build(self, file_name: str, result: TriageResult) -> dict:
        view = TriageView(result, self._redactor)
        period = view.time_range()
        sources = Counter(event.source for event in result.events)
        source_of_line = {event.line_number: event.source for event in result.events}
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
            "incidents": [self._incident(incident, source_of_line) for incident in result.incidents],
        }

    def _timeline(self, view: TriageView) -> list[dict]:
        """One entry per time step, including quiet ones, so the time axis is to scale."""
        rows = view.timeline()
        if not rows:
            return []
        counts: dict[str, dict[str, int]] = {}
        for row in rows:
            counts.setdefault(row["Start"], {})[row["Finding"]] = row["Lines"]
        step = view.time_step()
        bar, last = (datetime.fromisoformat(rows[i]["Start"]) for i in (0, -1))
        bars = []
        while bar <= last:
            found = counts.get(bar.isoformat(), {})
            suspicious = found.get(SUSPICIOUS, 0)
            bars.append({"start": bar.isoformat(), "normal": sum(found.values()) - suspicious,
                         "suspicious": suspicious})
            bar += step
        return bars

    def _incident(self, incident: Incident, source_of_line: dict[int, str]) -> dict:
        return {
            "id": incident.incident_id,
            "severity": incident.severity.name.lower(),
            "src_ips": list(incident.src_ips),
            "users": list(incident.users),
            "tactics": list(incident.tactics),
            "first_seen": self._time(incident.first_seen),
            "last_seen": self._time(incident.last_seen),
            "alerts": [self._alert(alert, source_of_line) for alert in incident.alerts],
        }

    def _alert(self, alert: Alert, source_of_line: dict[int, str]) -> dict:
        return {
            "rule_id": alert.rule_id,
            "title": alert.title,
            "severity": alert.severity.name.lower(),
            "technique": alert.technique,
            "tactic": tactic_of(alert.technique),
            "log_source": source_of_line[alert.line_numbers[0]],
            "src_ip": alert.src_ip,
            "users": list(alert.users),
            "lines": line_span(alert.line_numbers),
            "reason": self._redactor.redact(alert.reason),
            "first_seen": self._time(alert.first_seen),
        }

    @staticmethod
    def _time(value: datetime | None) -> str | None:
        """Clock time as written in the log; one log can mix lines with and without a UTC offset."""
        return value.replace(tzinfo=None).isoformat() if value else None
