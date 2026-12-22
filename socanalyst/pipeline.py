from collections.abc import Iterable
from dataclasses import dataclass

from socanalyst.correlation import Correlator
from socanalyst.detection import DetectionEngine
from socanalyst.models import Alert, Incident, LogEvent
from socanalyst.parsers import LogReader


@dataclass(frozen=True)
class TriageResult:
    events: list[LogEvent]
    skipped_lines: list[int]
    alerts: list[Alert]
    incidents: list[Incident]


class TriagePipeline:
    """Parse, detect and correlate: the rule-based part of triage, with no AI involved."""

    def __init__(
        self,
        reader: LogReader | None = None,
        engine: DetectionEngine | None = None,
        correlator: Correlator | None = None,
    ) -> None:
        self._reader = reader or LogReader()
        self._engine = engine or DetectionEngine()
        self._correlator = correlator or Correlator()

    def run_lines(self, lines: Iterable[str]) -> TriageResult:
        parsed = self._reader.read_lines(lines)
        alerts = self._engine.run(parsed.events)
        return TriageResult(parsed.events, parsed.skipped_lines, alerts, self._correlator.run(alerts))

    def run_file(self, path: str) -> TriageResult:
        with open(path, encoding="utf-8-sig", errors="replace") as file:
            return self.run_lines(file)
