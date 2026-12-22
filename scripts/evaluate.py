"""Evaluate detection on the golden set, and optionally the AI analyst and log chat.

Usage: python scripts/evaluate.py [--ai] [--report docs/EVALUATION.md]
Without --ai no model is called, so it runs in CI. --ai needs an AI provider key in .env; LLM_PROVIDER picks one.
Exits with 1 when any detection scenario is wrong.
"""

import argparse
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv

from socanalyst.analyzer import IncidentAnalyst, PromptBuilder
from socanalyst.config import PROJECT_ROOT, Settings
from socanalyst.evaluation import AnalystEvaluator, ChatEvaluator, DetectionEvaluator, EvaluationReport, GoldenSet
from socanalyst.knowledge import KnowledgeBase
from socanalyst.privacy import Redactor

GOLDEN_DIR = os.path.join(PROJECT_ROOT, "eval", "golden")


def main(args: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ai", action="store_true", help="also evaluate the AI analyst and the log chat")
    parser.add_argument("--report", default="", help="write a Markdown report to this file")
    options = parser.parse_args(args)

    scenarios = GoldenSet.load(GOLDEN_DIR)
    detection = DetectionEvaluator().run(scenarios)
    print(f"Detection: {detection.passed}/{len(scenarios)} scenarios correct, precision {detection.precision:.0%}, "
          f"recall {detection.recall:.0%}, false alarms on benign logs: {len(detection.false_alarm_scenarios)}")
    for result in detection.results:
        if not result.passed:
            print(f"  WRONG {result.scenario.name}: expected {sorted(result.scenario.expected_rules)} "
                  f"{result.expected_incidents}, found {sorted(result.found_rules)} {result.found_incidents}")

    analyst_results = chat_results = None
    model_label = ""
    settings = Settings.from_environment()
    if options.ai:
        load_dotenv(os.path.join(PROJECT_ROOT, ".env"))
        settings = Settings.from_environment()
        choice = settings.ai.default()
        if choice is None:
            print("No AI provider key is set; skipping the AI evaluation.")
        else:
            model_label = choice.label
            print(f"Evaluating {model_label}")
            model = choice.create()
            knowledge = KnowledgeBase.open(settings.chroma_dir)
            knowledge.ensure_built(settings.knowledge_dir)
            attacks = [scenario for scenario in scenarios if not scenario.is_benign]
            analyst_results = AnalystEvaluator(IncidentAnalyst(knowledge, model, PromptBuilder(Redactor()))).run(
                attacks)
            print(f"AI analyst: {sum(r.passed for r in analyst_results)}/{len(analyst_results)} answers pass")
            chat_results = ChatEvaluator(model).run(scenarios)
            print(f"Log chat: {sum(r.passed for r in chat_results)}/{len(chat_results)} answers pass")

    if options.report:
        report = EvaluationReport().build(detection, analyst_results, chat_results, model_label,
                                          datetime.date.today().isoformat())
        with open(options.report, "w", encoding="utf-8", newline="\n") as file:
            file.write(report)
        print(f"Report written to {options.report}")
    return 0 if detection.all_passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
