from collections.abc import Sequence

from socanalyst.analyzer.prompt_builder import PromptBuilder
from socanalyst.analyzer.schemas import IncidentAssessment, IncidentReport
from socanalyst.knowledge import KnowledgeBase, Passage
from socanalyst.llm import LanguageModel
from socanalyst.models import Incident, LogEvent, Severity


class AnalysisError(Exception):
    """The model did not return a valid assessment, even after a retry."""


class IncidentAnalyst:
    """Explains one incident with the help of retrieved references and returns a validated assessment."""

    MAX_PASSAGES = 10
    TECHNIQUE_PREFIX = "MITRE ATT&CK "
    _LEVELS = ("low", "medium", "high", "critical")

    def __init__(
        self, knowledge: KnowledgeBase, model: LanguageModel, prompts: PromptBuilder, attempts: int = 2
    ) -> None:
        self._knowledge = knowledge
        self._model = model
        self._prompts = prompts
        self._attempts = attempts

    def analyse(self, incident: Incident, events: Sequence[LogEvent]) -> IncidentReport:
        passages, links = self._retrieve(incident)
        lines = {event.line_number: event for event in events}
        prompt = self._prompts.build(incident, lines, passages)
        assessment = self._ask(prompt, incident, passages)
        return IncidentReport(incident, self._apply_guardrails(assessment, incident), passages, links)

    def _retrieve(self, incident: Incident) -> tuple[list[Passage], tuple[tuple[str, str], ...]]:
        """Look up each ATT&CK technique by id, then search for matching OWASP entries and playbooks."""
        unique: dict[str, Passage] = {}
        links: dict[tuple[str, str], None] = {}
        techniques: dict[str, list[str]] = {}
        for alert in incident.alerts:
            techniques.setdefault(alert.technique, []).append(alert.title)
        for technique, titles in techniques.items():
            passage = self._knowledge.get(f"{self.TECHNIQUE_PREFIX}{technique}")
            if passage:
                unique[passage.reference] = passage
                links.update(dict.fromkeys((title, passage.reference) for title in titles))
        for title in dict.fromkeys(alert.title for alert in incident.alerts):
            for passage in self._knowledge.search(f"{title}: prevention and incident response", top_k=2):
                unique.setdefault(passage.reference, passage)
                links[(title, passage.reference)] = None
        return list(unique.values())[: self.MAX_PASSAGES], tuple(links)

    def _ask(self, prompt: str, incident: Incident, passages: Sequence[Passage]) -> IncidentAssessment:
        references = {passage.reference for passage in passages} | {"none"}
        techniques = {alert.technique for alert in incident.alerts}
        techniques |= {technique.split(".")[0] for technique in techniques}
        feedback = ""
        for _ in range(self._attempts):
            raw = self._model.generate_json(self._prompts.system, prompt + feedback, IncidentAssessment)
            try:
                assessment = self._tidy_references(IncidentAssessment.model_validate_json(raw), references)
                self._check(assessment, references, techniques)
                return assessment
            except ValueError as error:
                feedback = f"\n\nYour previous answer was rejected: {error}\nAnswer again with valid JSON only."
        raise AnalysisError("The AI analyst returned an invalid answer twice. Showing the rule findings only.")

    @staticmethod
    def _tidy_references(assessment: IncidentAssessment, references: set[str]) -> IncidentAssessment:
        """Models sometimes copy the whole passage line; keep only the reference name it starts with."""

        def tidy(reference: str) -> str:
            text = reference.strip().lstrip("[")
            return next((known for known in references if text.startswith(known)), reference)

        return assessment.model_copy(
            update={
                "techniques": [n.model_copy(update={"reference": tidy(n.reference)}) for n in assessment.techniques],
                "actions": [a.model_copy(update={"reference": tidy(a.reference)}) for a in assessment.actions],
            }
        )

    @staticmethod
    def _check(assessment: IncidentAssessment, references: set[str], techniques: set[str]) -> None:
        for note in assessment.techniques:
            if note.technique not in techniques:
                raise ValueError(f"technique '{note.technique}' is not one of the incident's techniques")
        for item in [*assessment.techniques, *assessment.actions]:
            if item.reference not in references:
                raise ValueError(f"reference '{item.reference}' is not one of the provided passages")

    def _apply_guardrails(self, assessment: IncidentAssessment, incident: Incident) -> IncidentAssessment:
        """The AI may disagree with the rules, but a person must confirm before a serious incident is dropped."""
        changes: dict = {}
        notes = []
        if incident.severity >= Severity.HIGH and assessment.verdict == "false_positive":
            changes["verdict"] = "needs_review"
            notes.append("Marked for review: a high-severity incident cannot be closed as a false positive by AI.")
        lowest = self._LEVELS[max(incident.severity - 2, 0)]
        if self._LEVELS.index(assessment.severity) < self._LEVELS.index(lowest):
            changes["severity"] = lowest
            notes.append(f"Severity kept at {lowest}: AI may lower the rule severity by one level at most.")
        if notes:
            changes["summary"] = " ".join([assessment.summary, *notes])
        return assessment.model_copy(update=changes)
