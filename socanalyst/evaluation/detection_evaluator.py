from collections.abc import Sequence
from dataclasses import dataclass

from socanalyst.detection import default_rules
from socanalyst.evaluation.scenario import Scenario
from socanalyst.models import Incident
from socanalyst.pipeline import TriagePipeline


@dataclass(frozen=True)
class ScenarioResult:
    scenario: Scenario
    found_rules: frozenset[str]
    found_incidents: tuple[tuple[str, str], ...]
    skipped: int

    @property
    def expected_incidents(self) -> tuple[tuple[str, str], ...]:
        return tuple(sorted((e.source, e.severity) for e in self.scenario.expected_incidents))

    @property
    def rules_ok(self) -> bool:
        return self.found_rules == self.scenario.expected_rules

    @property
    def incidents_ok(self) -> bool:
        return self.found_incidents == self.expected_incidents

    @property
    def passed(self) -> bool:
        return self.rules_ok and self.incidents_ok and self.skipped == self.scenario.expected_skipped


@dataclass(frozen=True)
class RuleScore:
    rule_id: str
    true_positives: int
    false_positives: int
    false_negatives: int

    @property
    def precision(self) -> float:
        found = self.true_positives + self.false_positives
        return self.true_positives / found if found else 1.0

    @property
    def recall(self) -> float:
        expected = self.true_positives + self.false_negatives
        return self.true_positives / expected if expected else 1.0


@dataclass(frozen=True)
class DetectionReport:
    results: tuple[ScenarioResult, ...]
    rule_scores: tuple[RuleScore, ...]

    @property
    def passed(self) -> int:
        return sum(1 for result in self.results if result.passed)

    @property
    def all_passed(self) -> bool:
        return self.passed == len(self.results)

    @property
    def false_alarm_scenarios(self) -> list[str]:
        return [r.scenario.name for r in self.results if r.scenario.is_benign and r.found_rules]

    @property
    def precision(self) -> float:
        return RuleScore("all", *self._totals()).precision

    @property
    def recall(self) -> float:
        return RuleScore("all", *self._totals()).recall

    def _totals(self) -> tuple[int, int, int]:
        return tuple(sum(getattr(s, name) for s in self.rule_scores)
                     for name in ("true_positives", "false_positives", "false_negatives"))


class DetectionEvaluator:
    """Runs the rule-based pipeline on labelled scenarios and scores each rule, scenario by scenario."""

    def __init__(self, pipeline: TriagePipeline | None = None) -> None:
        self._pipeline = pipeline or TriagePipeline()

    def run(self, scenarios: Sequence[Scenario]) -> DetectionReport:
        results = tuple(self._run_one(scenario) for scenario in scenarios)
        return DetectionReport(results, self._score_rules(results))

    def _run_one(self, scenario: Scenario) -> ScenarioResult:
        result = self._pipeline.run_lines(scenario.lines)
        incidents = tuple(sorted((self.source_of(i), i.severity.name) for i in result.incidents))
        return ScenarioResult(scenario, frozenset(a.rule_id for a in result.alerts), incidents,
                              len(result.skipped_lines))

    @staticmethod
    def source_of(incident: Incident) -> str:
        return ", ".join(incident.src_ips) or "user " + ", ".join(incident.users)

    @staticmethod
    def _score_rules(results: Sequence[ScenarioResult]) -> tuple[RuleScore, ...]:
        scores = []
        for rule_id in sorted((rule.rule_id for rule in default_rules()), key=lambda r: int(r[1:])):
            expected = [rule_id in r.scenario.expected_rules for r in results]
            found = [rule_id in r.found_rules for r in results]
            pairs = list(zip(expected, found, strict=True))
            scores.append(RuleScore(rule_id, pairs.count((True, True)), pairs.count((False, True)),
                                    pairs.count((True, False))))
        return tuple(scores)
