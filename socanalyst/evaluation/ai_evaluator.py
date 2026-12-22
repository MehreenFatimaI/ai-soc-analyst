import re
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from socanalyst.analyzer import AnalysisError, IncidentAnalyst
from socanalyst.chat import LogChat, LogTools
from socanalyst.evaluation.detection_evaluator import DetectionEvaluator
from socanalyst.evaluation.scenario import Scenario
from socanalyst.llm import LanguageModel, LlmError
from socanalyst.models import Severity
from socanalyst.pipeline import TriagePipeline
from socanalyst.privacy import Redactor

_LINE_CITATION = re.compile(r"\blines?\s+\d+", re.IGNORECASE)


@dataclass(frozen=True)
class AnalystResult:
    scenario: str
    incident_id: str
    source: str
    severity: str = ""
    error: str = ""
    verdict: str = ""
    technique_coverage: float = 0.0
    cites_lines: bool = False
    names_source: bool = False
    has_immediate_action: bool = False
    seconds: float = 0.0

    @property
    def answered(self) -> bool:
        return not self.error

    @property
    def needs_immediate_action(self) -> bool:
        return self.severity in (Severity.HIGH.name, Severity.CRITICAL.name)

    @property
    def passed(self) -> bool:
        return (self.answered and self.verdict == "true_positive" and self.technique_coverage == 1.0
                and self.cites_lines and self.names_source
                and (self.has_immediate_action or not self.needs_immediate_action))


@dataclass(frozen=True)
class ChatResult:
    scenario: str
    question: str
    answer: str
    problems: tuple[str, ...]
    seconds: float

    @property
    def passed(self) -> bool:
        return not self.problems


class AnalystEvaluator:
    """Asks the AI analyst about every incident in the attack scenarios and checks what it says."""

    def __init__(self, analyst: IncidentAnalyst, pipeline: TriagePipeline | None = None,
                 clock: Callable[[], float] = time.perf_counter) -> None:
        self._analyst = analyst
        self._pipeline = pipeline or TriagePipeline()
        self._clock = clock

    def run(self, scenarios: Sequence[Scenario]) -> list[AnalystResult]:
        results = []
        for scenario in scenarios:
            triage = self._pipeline.run_lines(scenario.lines)
            for incident in triage.incidents:
                results.append(self._evaluate(scenario.name, incident, triage.events))
        return results

    def _evaluate(self, scenario: str, incident, events) -> AnalystResult:
        source = DetectionEvaluator.source_of(incident)
        started = self._clock()
        try:
            report = self._analyst.analyse(incident, events)
        except (AnalysisError, LlmError) as error:
            return AnalystResult(scenario, incident.incident_id, source, incident.severity.name, error=str(error))
        assessment = report.assessment
        expected = {alert.technique.split(".")[0] for alert in incident.alerts}
        explained = {note.technique.split(".")[0] for note in assessment.techniques}
        text = " ".join([assessment.summary, *(note.explanation for note in assessment.techniques)])
        named = all(ip in assessment.summary for ip in incident.src_ips)
        return AnalystResult(
            scenario=scenario,
            incident_id=incident.incident_id,
            source=source,
            severity=incident.severity.name,
            verdict=assessment.verdict,
            technique_coverage=len(expected & explained) / len(expected),
            cites_lines=bool(_LINE_CITATION.search(text)),
            names_source=named,
            has_immediate_action=any(action.priority == "immediate" for action in assessment.actions),
            seconds=self._clock() - started,
        )


class ChatEvaluator:
    """Asks each scenario's chat questions in one conversation and checks the answers for required words."""

    def __init__(self, model: LanguageModel, pipeline: TriagePipeline | None = None,
                 clock: Callable[[], float] = time.perf_counter) -> None:
        self._model = model
        self._pipeline = pipeline or TriagePipeline()
        self._clock = clock

    def run(self, scenarios: Sequence[Scenario]) -> list[ChatResult]:
        results = []
        for scenario in (s for s in scenarios if s.chat_checks):
            chat = LogChat(self._model, LogTools(self._pipeline.run_lines(scenario.lines), Redactor()))
            for check in scenario.chat_checks:
                started = self._clock()
                try:
                    answer = chat.ask(check.question)
                except LlmError as error:
                    results.append(ChatResult(scenario.name, check.question, "", (f"no answer: {error}",), 0.0))
                    continue
                lowered = answer.lower()
                problems = tuple(
                    [f"missing '{word}'" for word in check.must_include if word.lower() not in lowered]
                    + [f"contains '{word}'" for word in check.must_not_include if word.lower() in lowered]
                )
                results.append(ChatResult(scenario.name, check.question, answer, problems, self._clock() - started))
        return results
