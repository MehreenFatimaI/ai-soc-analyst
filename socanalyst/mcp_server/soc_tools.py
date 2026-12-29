import os
from collections.abc import Callable
from pathlib import Path

from socanalyst.analyzer import AnalysisError, IncidentAnalyst
from socanalyst.chat import LogTools
from socanalyst.guard import BlockPlanner
from socanalyst.intel import IpReputationChecker
from socanalyst.llm import LlmError
from socanalyst.models import Severity
from socanalyst.pipeline import TriagePipeline, TriageResult
from socanalyst.privacy import Redactor

LOG_EXTENSIONS = (".log", ".txt")


class SocTools:
    """The tools an AI agent gets over MCP. They only read logs inside one folder and never change the system."""

    def __init__(self, log_dir: str, reputation: IpReputationChecker, pipeline: TriagePipeline | None = None,
                 analyst: Callable[[], IncidentAnalyst] | None = None) -> None:
        self._log_dir = os.path.realpath(log_dir)
        self._reputation = reputation
        self._pipeline = pipeline or TriagePipeline()
        self._analyst = analyst
        self._result: TriageResult | None = None
        self._tools: LogTools | None = None
        self._file = ""

    def read_only_functions(self) -> list[Callable]:
        return [self.list_log_files, self.open_log, self.overview, self.list_incidents, self.get_incident,
                self.search_events, self.top_values, self.get_lines, self.check_ip, self.propose_containment]

    def list_log_files(self) -> list[str]:
        """Log files that can be opened, relative to the log folder of this server."""
        names = []
        for folder, _, files in os.walk(self._log_dir):
            names += [os.path.relpath(os.path.join(folder, f), self._log_dir).replace("\\", "/")
                      for f in files if f.endswith(LOG_EXTENSIONS)]
        return sorted(names)

    def open_log(self, file_name: str) -> dict:
        """Read one log file from list_log_files, run the detection rules on it and make it the current log.
        Returns an overview of the log."""
        path = os.path.realpath(os.path.join(self._log_dir, file_name))
        if not Path(path).is_relative_to(self._log_dir) or not path.endswith(LOG_EXTENSIONS):
            raise ValueError("Only .log or .txt files inside the server's log folder can be opened.")
        if not os.path.isfile(path):
            raise ValueError(f"No log file {file_name}. Use list_log_files to see what exists.")
        self._result = self._pipeline.run_file(path)
        self._tools = LogTools(self._result, Redactor(), self._reputation)
        self._file = file_name
        return {"file": file_name, **self._tools.overview()}

    def overview(self) -> dict:
        """Size, time range, sources, alerts and incidents of the current log."""
        return {"file": self._file, **self._current().overview()}

    def list_incidents(self) -> list[dict]:
        """All incidents in the current log, most severe first."""
        return self._current().list_incidents()

    def get_incident(self, incident_id: str) -> dict:
        """One incident of the current log with its alerts and log line numbers. incident_id looks like INC-001."""
        return self._current().get_incident(incident_id)

    def search_events(self, ip: str = "", user: str = "", action: str = "", text: str = "", status: int = 0) -> dict:
        """Find events in the current log. Filters are optional and combined. action is one of web_request,
        login_failed, login_success, invalid_user, sudo, other. Returns the match count and up to 30 lines."""
        return self._current().search_events(ip, user, action, text, status)

    def top_values(self, field: str, limit: int = 10) -> dict:
        """Most common values of src_ip, user, action, status, target or user_agent in the current log."""
        return self._current().top_values(field, limit)

    def get_lines(self, start: int, end: int) -> list[str]:
        """Lines start to end of the current log (at most 30), with secrets redacted."""
        return self._current().get_lines(start, end)

    def check_ip(self, ip: str) -> dict:
        """Offline reputation of an IP: its kind and the local blocklists that name it. Nothing is sent out."""
        reputation = self._reputation.check(ip)
        return {"ip": reputation.ip, "category": reputation.category, "blocklists": list(reputation.lists)}

    def propose_containment(self, min_severity: str = "high") -> dict:
        """Proposed IP blocks and account locks for incidents at or above min_severity (low, medium, high,
        critical). This only proposes; a person must approve and apply every action."""
        try:
            level = Severity[min_severity.strip().upper()]
        except KeyError as error:
            raise ValueError("min_severity must be low, medium, high or critical.") from error
        plan = BlockPlanner(self._reputation, level).plan(self._require_result().incidents)
        return {
            "applied": False,
            "actions": [{"action": a.kind, "target": a.target, "incident": a.incident_id, "severity": a.severity}
                        for a in plan.actions],
            "notes": list(plan.notes),
        }

    def analyse_incident(self, incident_id: str) -> dict:
        """Ask the AI analyst to explain one incident of the current log. Sends the redacted log lines of that
        incident to the configured AI provider (Gemini, Groq, OpenAI or Claude). Returns verdict, summary, techniques
        and recommended actions."""
        if self._analyst is None:
            raise ValueError("The AI analyst is off: add an AI provider key to .env for this server.")
        result = self._require_result()
        incident = next((i for i in result.incidents if i.incident_id == incident_id.strip().upper()), None)
        if incident is None:
            raise ValueError(f"No incident {incident_id}. Use list_incidents to see the ids.")
        try:
            assessment = self._analyst().analyse(incident, result.events).assessment
        except (AnalysisError, LlmError) as error:
            raise ValueError(f"AI analysis unavailable: {error}") from error
        return assessment.model_dump()

    def _require_result(self) -> TriageResult:
        if self._result is None:
            raise ValueError("No log is open. Call list_log_files, then open_log first.")
        return self._result

    def _current(self) -> LogTools:
        self._require_result()
        assert self._tools is not None
        return self._tools
