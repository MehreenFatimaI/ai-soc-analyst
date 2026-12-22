import re

from socanalyst.detection.base import EventRule
from socanalyst.models import Action, LogEvent, Severity


class RootShellViaSudo(EventRule):
    rule_id, title, severity, technique = "D10", "Root shell opened with sudo", Severity.MEDIUM, "T1548.003"
    reason = "A user opened a root shell through sudo"
    _SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "su"}

    def matches(self, event: LogEvent) -> bool:
        if event.action != Action.SUDO or not event.target.strip():
            return False
        program = event.target.split()[0].rsplit("/", 1)[-1]
        return program in self._SHELLS


class AdminAccountChange(EventRule):
    rule_id, title, severity, technique = "D11", "Account created or made admin", Severity.HIGH, "T1136.001"
    reason = "A local account was created or added to an admin group"
    _COMMAND = re.compile(r"\b(useradd|adduser)\b|\busermod\b.*-a?G\s*\S*(sudo|wheel|admin)", re.IGNORECASE)

    def matches(self, event: LogEvent) -> bool:
        return event.action == Action.SUDO and bool(self._COMMAND.search(event.target))
