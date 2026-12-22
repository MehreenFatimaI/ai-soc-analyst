from collections import Counter
from collections.abc import Callable

from socanalyst.app.views import line_span
from socanalyst.intel import IpReputationChecker, ThreatIntel
from socanalyst.models import Incident, LogEvent
from socanalyst.pipeline import TriageResult
from socanalyst.privacy import Redactor

FIELDS = ("src_ip", "user", "action", "status", "target", "user_agent")


class LogTools:
    """Read-only questions the chat model may ask about one triaged log. Every log line it returns is redacted."""

    MAX_LINES = 30

    def __init__(self, result: TriageResult, redactor: Redactor,
                 reputation: IpReputationChecker | None = None) -> None:
        self._result = result
        self._redactor = redactor
        self._reputation = reputation or IpReputationChecker(ThreatIntel({}))
        self._by_line = {event.line_number: event for event in result.events}

    def functions(self) -> list[Callable]:
        return [self.overview, self.list_incidents, self.get_incident, self.search_events, self.top_values,
                self.get_lines, self.check_ip]

    def overview(self) -> dict:
        """Size of the log, its first and last timestamp, log sources, and how many alerts and incidents were found."""
        events = self._result.events
        stamps = [event.timestamp for event in events if event.timestamp]
        return {
            "events": len(events),
            "unreadable_lines": len(self._result.skipped_lines),
            "sources": dict(Counter(event.source for event in events)),
            "first_timestamp": stamps[0].isoformat() if stamps else None,
            "last_timestamp": stamps[-1].isoformat() if stamps else None,
            "alerts": len(self._result.alerts),
            "incidents": len(self._result.incidents),
        }

    def list_incidents(self) -> list[dict]:
        """All incidents found by the detection rules, most severe first."""
        return [self._incident_summary(incident) for incident in self._result.incidents]

    def get_incident(self, incident_id: str) -> dict:
        """One incident with each of its alerts and the log line numbers behind them. incident_id looks like INC-001."""
        incident = next((i for i in self._result.incidents if i.incident_id == incident_id.strip().upper()), None)
        if incident is None:
            return {"error": f"No incident {incident_id}. Use list_incidents to see the ids."}
        details = self._incident_summary(incident)
        details["alerts"] = [
            {
                "rule": alert.rule_id,
                "title": alert.title,
                "severity": alert.severity.name.lower(),
                "technique": alert.technique,
                "lines": line_span(alert.line_numbers),
                "reason": alert.reason,
            }
            for alert in incident.alerts
        ]
        return details

    def search_events(self, ip: str = "", user: str = "", action: str = "", text: str = "", status: int = 0) -> dict:
        """Find log events. Every filter is optional; filters given together must all match.
        action is one of web_request, login_failed, login_success, invalid_user, sudo, other.
        text is searched case-insensitively in the raw line. status is an HTTP status code such as 404.
        Returns how many events matched and up to 30 of the matching lines."""
        matches = [
            event
            for event in self._result.events
            if (not ip or event.src_ip == ip.strip())
            and (not user or event.user == user.strip())
            and (not action or event.action == action.strip())
            and (not text or text.lower() in event.raw.lower())
            and (not status or event.status == status)
        ]
        return {"matches": len(matches), "lines": self._lines(matches)}

    def top_values(self, field: str, limit: int = 10) -> dict:
        """The most common values of one field and how often each appears.
        field is one of src_ip, user, action, status, target, user_agent."""
        if field not in FIELDS:
            return {"error": f"Unknown field {field}. Use one of: {', '.join(FIELDS)}."}
        counts = Counter(getattr(event, field) for event in self._result.events if getattr(event, field))
        return {str(value): count for value, count in counts.most_common(max(1, min(limit, 25)))}

    def get_lines(self, start: int, end: int) -> list[str]:
        """The log lines from start to end, inclusive, at most 30 at a time."""
        end = min(end, start + self.MAX_LINES - 1)
        return self._lines([self._by_line[n] for n in range(start, end + 1) if n in self._by_line])

    def check_ip(self, ip: str) -> dict:
        """Offline reputation of an IP address: its kind (public, private, documentation, ...), the local
        blocklists that name it, and how many log events it sent."""
        reputation = self._reputation.check(ip)
        return {
            "ip": reputation.ip,
            "category": reputation.category,
            "blocklists": list(reputation.lists),
            "events_in_log": sum(1 for event in self._result.events if event.src_ip == reputation.ip),
        }

    def _lines(self, events: list[LogEvent]) -> list[str]:
        return [f"line {e.line_number}: {self._redactor.redact(e.raw)}" for e in events[: self.MAX_LINES]]

    @staticmethod
    def _incident_summary(incident: Incident) -> dict:
        return {
            "id": incident.incident_id,
            "title": incident.title,
            "severity": incident.severity.name.lower(),
            "source_ips": list(incident.src_ips),
            "users": list(incident.users),
            "attack_stages": list(incident.tactics),
            "alert_count": len(incident.alerts),
        }
