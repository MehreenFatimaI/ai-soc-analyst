import itertools

from socanalyst.analyzer import AnalysisError
from socanalyst.analyzer.schemas import IncidentAssessment, IncidentReport, ResponseAction, TechniqueNote
from socanalyst.evaluation import (
    AnalystEvaluator,
    ChatCheck,
    ChatEvaluator,
    DetectionEvaluator,
    EvaluationReport,
    GoldenSetBuilder,
    Scenario,
)
from socanalyst.evaluation.ai_evaluator import AnalystResult
from socanalyst.llm import LlmError

SCENARIOS = {s.name: s for s in GoldenSetBuilder().build()}


def assessment(summary: str, techniques: list[str], priority: str = "immediate") -> IncidentAssessment:
    return IncidentAssessment(
        verdict="true_positive", severity="high", summary=summary, confidence=0.9,
        techniques=[TechniqueNote(technique=t, explanation="Seen in lines 1 to 6.", reference="none")
                    for t in techniques],
        actions=[ResponseAction(action="Block the IP", priority=priority, reference="none")],
    )


class FakeAnalyst:
    def __init__(self, make):
        self._make = make

    def analyse(self, incident, events):
        return IncidentReport(incident, self._make(incident), [])


def fake_clock():
    return itertools.count(0, 2).__next__


def test_good_answer_passes():
    analyst = FakeAnalyst(lambda i: assessment(f"Attack from {i.src_ips[0]}.", ["T1110", "T1078"]))

    [result] = AnalystEvaluator(analyst, clock=fake_clock()).run([SCENARIOS["brute_force_success"]])

    assert result.passed
    assert (result.technique_coverage, result.seconds, result.severity) == (1.0, 2, "HIGH")


def test_missing_technique_and_source_fail():
    analyst = FakeAnalyst(lambda i: assessment("Someone guessed a password.", ["T1110"]))

    [result] = AnalystEvaluator(analyst).run([SCENARIOS["brute_force_success"]])

    assert result.technique_coverage == 0.5
    assert not result.names_source
    assert not result.passed


def test_immediate_action_is_only_required_for_high_incidents():
    analyst = FakeAnalyst(lambda i: assessment(f"Scan from {i.src_ips[0]}.", ["T1595"], priority="later"))

    [medium] = AnalystEvaluator(analyst).run([SCENARIOS["directory_scan"]])

    assert medium.passed


def test_model_errors_are_recorded_not_raised():
    def fail(incident):
        raise AnalysisError("invalid twice")

    [result] = AnalystEvaluator(FakeAnalyst(fail)).run([SCENARIOS["brute_force_failed"]])

    assert (result.answered, result.passed, result.error) == (False, False, "invalid twice")


class FakeChatModel:
    def __init__(self, answers):
        self._answers = iter(answers)

    def start_chat(self, system, tools):
        return self

    def send(self, message):
        answer = next(self._answers)
        if isinstance(answer, Exception):
            raise answer
        return answer


def test_chat_checks_required_and_forbidden_words():
    scenario = Scenario("s", "", SCENARIOS["full_compromise"].lines, chat_checks=(
        ChatCheck("Who?", ("198.51.100.23",)),
        ChatCheck("Safe?", must_not_include=("all clear",)),
        ChatCheck("Again?", ("x",)),
    ))
    model = FakeChatModel(["It was 198.51.100.23.", "All clear!", LlmError("down")])

    results = ChatEvaluator(model).run([scenario])

    assert [r.passed for r in results] == [True, False, False]
    assert results[1].problems == ("contains 'all clear'",)
    assert results[2].problems == ("no answer: down",)


def test_report_has_every_section():
    detection = DetectionEvaluator().run(list(SCENARIOS.values()))
    analyst = [AnalystResult("a", "INC-001", "203.0.113.9", "HIGH", error="503"),
               AnalystResult("b", "INC-001", "203.0.113.9", "HIGH", verdict="true_positive", technique_coverage=1.0,
                             cites_lines=True, names_source=True, has_immediate_action=True, seconds=3.0)]

    text = EvaluationReport().build(detection, analyst, [], model="test-model", date="2026-12-22")

    assert "| Scenarios fully correct | 15/15 (100%) |" in text
    assert "1/2 (50%), 1 not answered because the model was unavailable" in text
    assert "## AI analyst (test-model)" in text
    assert "Median time per incident: 3.0 s." in text
    assert "## Log chat (test-model)" in text
