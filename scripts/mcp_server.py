"""Run the AI SOC Analyst as an MCP server over stdio, so agents such as Claude Code can use its tools.

Usage: python scripts/mcp_server.py [log folder, default: samples]
Add it to Claude Code with:  claude mcp add ai-soc-analyst -- <path to python> <path to this script> <log folder>
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv

from socanalyst.analyzer import IncidentAnalyst, PromptBuilder
from socanalyst.config import PROJECT_ROOT, Settings
from socanalyst.intel import IpReputationChecker, ThreatIntel
from socanalyst.knowledge import KnowledgeBase
from socanalyst.llm import GeminiClient
from socanalyst.mcp_server import SocTools, build_server
from socanalyst.privacy import Redactor


class LazyAnalyst:
    """Builds the analyst on first use, so starting the server stays fast and needs no knowledge base."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._analyst: IncidentAnalyst | None = None

    def __call__(self) -> IncidentAnalyst:
        if self._analyst is None:
            knowledge = KnowledgeBase.open(self._settings.chroma_dir)
            knowledge.ensure_built(self._settings.knowledge_dir)
            model = GeminiClient(self._settings.gemini_api_key, self._settings.gemini_model)
            self._analyst = IncidentAnalyst(knowledge, model, PromptBuilder(Redactor()))
        return self._analyst


def main(args: list[str]) -> None:
    load_dotenv(os.path.join(PROJECT_ROOT, ".env"))
    settings = Settings.from_environment()
    log_dir = args[0] if args else os.path.join(PROJECT_ROOT, "samples")
    reputation = IpReputationChecker(ThreatIntel.load(settings.threat_intel_dir))
    analyst = LazyAnalyst(settings) if settings.gemini_api_key else None
    build_server(SocTools(log_dir, reputation, analyst=analyst)).run("stdio")


if __name__ == "__main__":
    main(sys.argv[1:])
