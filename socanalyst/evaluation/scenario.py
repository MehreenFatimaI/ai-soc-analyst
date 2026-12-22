import json
import os
from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class ExpectedIncident:
    source: str  # A source IP, or "user <name>" for an incident without one.
    severity: str


@dataclass(frozen=True)
class ChatCheck:
    question: str
    must_include: tuple[str, ...] = ()
    must_not_include: tuple[str, ...] = ()


@dataclass(frozen=True)
class Scenario:
    """One labelled log: what the detection rules and the correlator are expected to find in it."""

    name: str
    description: str
    lines: tuple[str, ...]
    expected_rules: frozenset[str] = frozenset()
    expected_incidents: tuple[ExpectedIncident, ...] = ()
    expected_skipped: int = 0
    chat_checks: tuple[ChatCheck, ...] = field(default=())

    @property
    def is_benign(self) -> bool:
        return not self.expected_rules


class GoldenSet:
    """Stores scenarios as one .log file each plus a labels.json file a person can read and review."""

    LABELS = "labels.json"

    @classmethod
    def write(cls, folder: str, scenarios: list[Scenario]) -> None:
        os.makedirs(folder, exist_ok=True)
        labels = []
        for scenario in scenarios:
            with open(os.path.join(folder, f"{scenario.name}.log"), "w", encoding="utf-8", newline="\n") as file:
                file.write("\n".join(scenario.lines) + "\n")
            label = asdict(scenario)
            del label["lines"]
            label["expected_rules"] = sorted(scenario.expected_rules)
            labels.append(label)
        with open(os.path.join(folder, cls.LABELS), "w", encoding="utf-8", newline="\n") as file:
            json.dump(labels, file, indent=2)
            file.write("\n")

    @classmethod
    def load(cls, folder: str) -> list[Scenario]:
        with open(os.path.join(folder, cls.LABELS), encoding="utf-8") as file:
            labels = json.load(file)
        scenarios = []
        for label in labels:
            with open(os.path.join(folder, f"{label['name']}.log"), encoding="utf-8") as file:
                lines = tuple(file.read().splitlines())
            scenarios.append(
                Scenario(
                    name=label["name"],
                    description=label["description"],
                    lines=lines,
                    expected_rules=frozenset(label["expected_rules"]),
                    expected_incidents=tuple(ExpectedIncident(**i) for i in label["expected_incidents"]),
                    expected_skipped=label["expected_skipped"],
                    chat_checks=tuple(
                        ChatCheck(c["question"], tuple(c["must_include"]), tuple(c["must_not_include"]))
                        for c in label["chat_checks"]
                    ),
                )
            )
        return scenarios
