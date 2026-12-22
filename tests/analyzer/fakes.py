import json

from socanalyst.knowledge import Passage


class FakeModel:
    """Returns queued answers and records every prompt it was given."""

    def __init__(self, *answers: str) -> None:
        self._answers = list(answers)
        self.prompts: list[str] = []

    def generate_json(self, system: str, prompt: str, schema) -> str:
        self.prompts.append(prompt)
        return self._answers.pop(0)

    def start_chat(self, system, tools):
        raise NotImplementedError


class FakeKnowledge:
    def __init__(self, *references: str) -> None:
        self._passages = [Passage(ref, f"Title {ref}", "Source", "https://example.org", "text") for ref in references]
        self.queries: list[str] = []

    def get(self, reference: str) -> Passage | None:
        self.queries.append(f"get {reference}")
        return next((p for p in self._passages if p.reference == reference), None)

    def search(self, query: str, top_k: int = 4) -> list[Passage]:
        self.queries.append(query)
        return self._passages[:top_k]


def assessment_json(verdict: str = "true_positive", severity: str = "critical", technique: str = "T1110",
                    reference: str = "MITRE ATT&CK T1110") -> str:
    return json.dumps({
        "verdict": verdict,
        "severity": severity,
        "summary": "An attacker guessed the password of ali and took over the server.",
        "techniques": [{"technique": technique, "explanation": "8 failed logins, lines 1 to 8.",
                        "reference": reference}],
        "actions": [{"action": "Block 198.51.100.23 on the firewall", "priority": "immediate",
                     "reference": "Playbook PB-01"}],
        "confidence": 0.9,
    })
