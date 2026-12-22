"""Triage a log file and ask the AI analyst to explain the most severe incidents.

Usage: python scripts/analyse.py <log file> [number of incidents, default 3]
Needs GEMINI_API_KEY in the environment or in a .env file.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv

from socanalyst.analyzer import AnalysisError, IncidentAnalyst, IncidentReport, PromptBuilder
from socanalyst.config import Settings
from socanalyst.knowledge import KnowledgeBase
from socanalyst.llm import GeminiClient, LlmError
from socanalyst.pipeline import TriagePipeline
from socanalyst.privacy import Redactor


def print_report(report: IncidentReport) -> None:
    incident, assessment = report.incident, report.assessment
    print(f"=== {incident.incident_id} {incident.title}")
    print(f"Verdict: {assessment.verdict}  Severity: {assessment.severity}  Confidence: {assessment.confidence:.2f}")
    print(f"\n{assessment.summary}\n")
    for note in assessment.techniques:
        print(f"  {note.technique}: {note.explanation} [{note.reference}]")
    print("\nRecommended actions (a person approves each one):")
    for action in assessment.actions:
        print(f"  [{action.priority}] {action.action} [{action.reference}]")
    print()


def main(args: list[str]) -> int:
    if not 1 <= len(args) <= 2:
        print(__doc__)
        return 2

    load_dotenv()
    settings = Settings.from_environment()
    result = TriagePipeline().run_file(args[0])
    top = result.incidents[: int(args[1]) if len(args) == 2 else 3]
    print(f"{len(result.alerts)} alerts in {len(result.incidents)} incident(s); analysing {len(top)}.\n")
    if not settings.gemini_api_key:
        print("GEMINI_API_KEY is not set. Copy .env.example to .env and add your key; rule results: scripts/triage.py")
        return 1

    knowledge = KnowledgeBase.open(settings.chroma_dir)
    knowledge.ensure_built(settings.knowledge_dir)
    model = GeminiClient(settings.gemini_api_key, settings.gemini_model)
    analyst = IncidentAnalyst(knowledge, model, PromptBuilder(Redactor()))

    for incident in top:
        try:
            print_report(analyst.analyse(incident, result.events))
        except (AnalysisError, LlmError) as error:
            print(f"=== {incident.incident_id}: AI analysis unavailable ({error})\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
