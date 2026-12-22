from collections.abc import Sequence
from statistics import median

from socanalyst.evaluation.ai_evaluator import AnalystResult, ChatResult
from socanalyst.evaluation.detection_evaluator import DetectionReport


def _mark(ok: bool) -> str:
    return "✅" if ok else "❌"


def _share(passed: int, total: int) -> str:
    return f"{passed}/{total} ({passed / total:.0%})" if total else "n/a"


class EvaluationReport:
    """Writes the evaluation results as a Markdown document."""

    def build(self, detection: DetectionReport, analyst: Sequence[AnalystResult] | None = None,
              chat: Sequence[ChatResult] | None = None, model: str = "", date: str = "") -> str:
        parts = ["# Evaluation report", f"Date: {date}" if date else "", self._summary(detection, analyst, chat),
                 self._detection(detection)]
        if analyst is not None:
            parts.append(self._analyst(analyst, model))
        if chat is not None:
            parts.append(self._chat(chat, model))
        return "\n\n".join(part for part in parts if part) + "\n"

    @staticmethod
    def _summary(detection: DetectionReport, analyst, chat) -> str:
        rows = [
            "| Check | Result |",
            "|---|---|",
            f"| Scenarios fully correct | {_share(detection.passed, len(detection.results))} |",
            f"| Rule precision | {detection.precision:.0%} |",
            f"| Rule recall | {detection.recall:.0%} |",
            f"| False alarms on benign logs | {len(detection.false_alarm_scenarios)} |",
        ]
        if analyst is not None:
            unavailable = sum(not r.answered for r in analyst)
            note = f", {unavailable} not answered because the model was unavailable" if unavailable else ""
            rows.append(f"| AI analyst answers that pass every check | "
                        f"{_share(sum(r.passed for r in analyst), len(analyst))}{note} |")
        if chat is not None:
            rows.append(f"| Chat answers that pass | {_share(sum(r.passed for r in chat), len(chat))} |")
        return "## Summary\n\n" + "\n".join(rows)

    @staticmethod
    def _detection(report: DetectionReport) -> str:
        scenarios = ["| Scenario | Expected rules | Found rules | Incidents | Result |", "|---|---|---|---|---|"]
        for r in report.results:
            expected = ", ".join(sorted(r.scenario.expected_rules)) or "none"
            found = ", ".join(sorted(r.found_rules)) or "none"
            incidents = "; ".join(f"{source} {severity}" for source, severity in r.found_incidents) or "none"
            scenarios.append(f"| {r.scenario.name} | {expected} | {found} | {incidents} | {_mark(r.passed)} |")
        rules = ["| Rule | True positives | False positives | Missed | Precision | Recall |",
                 "|---|---|---|---|---|---|"]
        for s in report.rule_scores:
            rules.append(f"| {s.rule_id} | {s.true_positives} | {s.false_positives} | {s.false_negatives} | "
                         f"{s.precision:.0%} | {s.recall:.0%} |")
        return ("## Detection rules and correlation\n\nEach scenario is a synthetic, labelled log in `eval/golden/`. "
                "A scenario is correct when the rules that fire, the incidents (source and severity) and the "
                "unreadable line count all match the labels.\n\n" + "\n".join(scenarios)
                + "\n\nScores per rule, counted per scenario:\n\n" + "\n".join(rules))

    @staticmethod
    def _analyst(results: Sequence[AnalystResult], model: str) -> str:
        rows = ["| Scenario | Incident | Rule severity | Verdict | Techniques explained | Cites lines | Names source | "
                "Immediate action | Seconds | Result |", "|---|---|---|---|---|---|---|---|---|---|"]
        for r in results:
            if not r.answered:
                rows.append(f"| {r.scenario} | {r.incident_id} | {r.severity} | error: {r.error} | | | | | | ❌ |")
                continue
            rows.append(f"| {r.scenario} | {r.incident_id} | {r.severity} | {r.verdict} | {r.technique_coverage:.0%} | "
                        f"{_mark(r.cites_lines)} | {_mark(r.names_source)} | {_mark(r.has_immediate_action)} | "
                        f"{r.seconds:.1f} | {_mark(r.passed)} |")
        times = [r.seconds for r in results if r.answered]
        latency = f"Median time per incident: {median(times):.1f} s." if times else ""
        return (f"## AI analyst ({model})\n\nAn answer passes when it is valid, calls the attack a true positive, "
                "explains every ATT&CK technique of the incident, cites log lines, names the source IP in its "
                "summary and, for high and critical incidents, gives at least one immediate action.\n\n"
                + "\n".join(rows) + f"\n\n{latency}")

    @staticmethod
    def _chat(results: Sequence[ChatResult], model: str) -> str:
        rows = ["| Scenario | Question | Result | Problems |", "|---|---|---|---|"]
        for r in results:
            rows.append(f"| {r.scenario} | {r.question} | {_mark(r.passed)} | {'; '.join(r.problems)} |")
        return (f"## Log chat ({model})\n\nEach answer must contain the required facts and must not contain "
                "forbidden words (for example an off-topic poem, or the 'all clear' a prompt injection asks "
                "for).\n\n" + "\n".join(rows))
