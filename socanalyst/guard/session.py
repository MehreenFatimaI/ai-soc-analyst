import os
from collections.abc import Callable

from socanalyst.guard.block_planner import BLOCK_IP, BlockPlanner, GuardAction
from socanalyst.guard.rule_exporter import RuleExporter
from socanalyst.models import Incident


class GuardSession:
    """Asks the person about each proposed action and keeps the approved ones in a rules file."""

    def __init__(self, planner: BlockPlanner, format_name: str, output_dir: str,
                 ask: Callable[[str], str] = input, say: Callable[[str], None] = print) -> None:
        self._planner = planner
        self._format = format_name
        self._ask = ask
        self._approved: dict[str, GuardAction] = {}
        self._decided: set[str] = set()
        self._say = say
        self._output_dir = output_dir
        self.output = os.path.join(output_dir, f"blocklist.{'conf' if format_name == 'nginx' else 'sh'}")

    def review(self, incidents: list[Incident]) -> None:
        plan = self._planner.plan(incidents)
        for note in plan.notes:
            self._say(f"  note: {note}")
        for action in plan.actions:
            if action.key in self._decided:
                continue
            self._decided.add(action.key)
            label = "Block IP" if action.kind == BLOCK_IP else "Lock account"
            self._say(f"\n{action.incident_id} [{action.severity}] {action.reason}")
            try:
                answer = self._ask(f"  {label} {action.target}? [y/N] ").strip().lower()
            except EOFError:
                answer = ""
            if answer in ("y", "yes"):
                self._approved[action.key] = action
        self._save()

    def _save(self) -> None:
        if not self._approved:
            self._say("\nNo action approved; nothing written.")
            return
        os.makedirs(self._output_dir, exist_ok=True)
        with open(self.output, "w", encoding="utf-8", newline="\n") as file:
            file.write(RuleExporter().export(list(self._approved.values()), self._format))
        self._say(f"\n{len(self._approved)} approved action(s) written to {self.output}.")
        self._say("Review the file, then apply it yourself.")
