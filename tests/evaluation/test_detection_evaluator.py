from socanalyst.evaluation import DetectionEvaluator, ExpectedIncident, GoldenSetBuilder, Scenario
from socanalyst.evaluation.detection_evaluator import RuleScore

SQLI = '203.0.113.9 - - [22/Dec/2026:10:00:00 +0500] "GET /?id=1%27%20OR%201=1-- HTTP/1.1" 200 1 "-" "Mozilla/5.0"'
NORMAL = '192.0.2.10 - - [22/Dec/2026:10:00:00 +0500] "GET / HTTP/1.1" 200 1 "-" "Mozilla/5.0"'


def score(report, rule_id):
    return next(s for s in report.rule_scores if s.rule_id == rule_id)


def test_golden_set_is_fully_correct():
    report = DetectionEvaluator().run(GoldenSetBuilder().build())

    assert report.all_passed
    assert (report.precision, report.recall, report.false_alarm_scenarios) == (1.0, 1.0, [])


def test_missed_rule_counts_as_false_negative():
    scenario = Scenario("missed", "", (NORMAL,), frozenset({"D2"}), (ExpectedIncident("192.0.2.10", "HIGH"),))

    report = DetectionEvaluator().run([scenario])

    assert not report.results[0].passed
    assert score(report, "D2") == RuleScore("D2", 0, 0, 1)
    assert report.recall == 0.0


def test_alert_on_benign_log_is_a_false_alarm():
    report = DetectionEvaluator().run([Scenario("noisy", "", (SQLI,))])

    assert report.false_alarm_scenarios == ["noisy"]
    assert score(report, "D2").false_positives == 1
    assert report.precision == 0.0


def test_wrong_incident_severity_fails_the_scenario():
    scenario = Scenario("sev", "", (SQLI,), frozenset({"D2"}), (ExpectedIncident("203.0.113.9", "LOW"),))

    result = DetectionEvaluator().run([scenario]).results[0]

    assert result.rules_ok and not result.incidents_ok and not result.passed


def test_scores_default_to_perfect_when_nothing_is_expected_or_found():
    assert (RuleScore("D1", 0, 0, 0).precision, RuleScore("D1", 0, 0, 0).recall) == (1.0, 1.0)
