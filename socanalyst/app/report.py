from collections.abc import Mapping

from socanalyst.analyzer import IncidentReport
from socanalyst.app.views import line_span
from socanalyst.pipeline import TriageResult


class MarkdownReport:
    """A plain Markdown incident report the analyst can download and share."""

    def build(self, source: str, result: TriageResult, analyses: Mapping[str, IncidentReport]) -> str:
        parts = [
            "# Incident report",
            f"Log file: {source}",
            f"{len(result.events)} events, {len(result.skipped_lines)} unreadable lines, "
            f"{len(result.alerts)} alerts, {len(result.incidents)} incident(s).",
        ]
        for incident in result.incidents:
            parts.append(f"## {incident.incident_id} [{incident.severity.name}] {incident.title}")
            parts.extend(
                f"- {a.rule_id} {a.title} ({a.technique}), lines {line_span(a.line_numbers)}: {a.reason}"
                for a in incident.alerts
            )
            analysis = analyses.get(incident.incident_id)
            parts.append(self._analysis(analysis) if analysis else "_Not analysed by AI._")
        return "\n\n".join(parts) + "\n"

    @staticmethod
    def _analysis(report: IncidentReport) -> str:
        a = report.assessment
        lines = [
            f"**AI verdict:** {a.verdict}, severity {a.severity}, confidence {a.confidence:.0%}",
            "",
            a.summary,
            "",
            "**Recommended actions** (each needs approval by a person):",
        ]
        lines.extend(f"- [{x.priority}] {x.action} ({x.reference})" for x in a.actions)
        return "\n".join(lines)
