"""Ask questions about a log file in plain language. Usage: python scripts/chat.py <log file>
Needs GEMINI_API_KEY in the environment or in a .env file. Type 'exit' or an empty line to stop."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv

from socanalyst.chat import LogChat, LogTools
from socanalyst.config import PROJECT_ROOT, Settings
from socanalyst.intel import IpReputationChecker, ThreatIntel
from socanalyst.llm import GeminiClient, LlmError
from socanalyst.pipeline import TriagePipeline
from socanalyst.privacy import Redactor


def main(args: list[str]) -> int:
    if len(args) != 1:
        print(__doc__)
        return 2

    load_dotenv(os.path.join(PROJECT_ROOT, ".env"))
    settings = Settings.from_environment()
    if not settings.gemini_api_key:
        print("GEMINI_API_KEY is not set. Copy .env.example to .env and add your key.")
        return 1

    result = TriagePipeline().run_file(args[0])
    reputation = IpReputationChecker(ThreatIntel.load(settings.threat_intel_dir))
    model = GeminiClient(settings.gemini_api_key, settings.gemini_model)
    chat = LogChat(model, LogTools(result, Redactor(), reputation))
    print(f"{len(result.events)} events, {len(result.incidents)} incident(s). Ask a question, or 'exit' to stop.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in ("", "exit", "quit"):
            return 0
        try:
            print(f"\nAnalyst: {chat.ask(question)}")
        except LlmError as error:
            print(f"\nAnalyst unavailable: {error}")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
