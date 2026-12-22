import re
from datetime import datetime

from socanalyst.models import Action, LogEvent
from socanalyst.parsers.base import LogParser


class AuthLogParser(LogParser):
    """Parses Linux authentication logs (/var/log/auth.log, /var/log/secure) written by sshd and sudo."""

    source = "auth"

    _HEADER = r" \S+ (?P<process>[\w.-]+)(?:\[\d+\])?: (?P<message>.*)$"
    _SYSLOG = re.compile(r"^(?P<time>\w{3}\s+\d{1,2} \d\d:\d\d:\d\d)" + _HEADER)
    _ISO = re.compile(r"^(?P<time>\d{4}-\d\d-\d\dT\S+)" + _HEADER)

    _MESSAGES = (
        (Action.LOGIN_FAILED, re.compile(r"Failed \S+ for (?:invalid user )?(?P<user>\S+) from (?P<ip>\S+)")),
        (Action.LOGIN_SUCCESS, re.compile(r"Accepted \S+ for (?P<user>\S+) from (?P<ip>\S+)")),
        (Action.INVALID_USER, re.compile(r"Invalid user (?P<user>\S*) from (?P<ip>\S+)")),
        (Action.SUDO, re.compile(r"^\s*(?P<user>\S+) : .*COMMAND=(?P<command>.*)$")),
    )

    def __init__(self, year: int | None = None) -> None:
        # Classic syslog lines carry no year, so it is supplied by the caller.
        self._year = year or datetime.now().year

    def parse(self, line: str, line_number: int) -> LogEvent | None:
        match = self._SYSLOG.match(line) or self._ISO.match(line)
        if not match:
            return None
        action, details = self._classify(match["process"], match["message"])
        return LogEvent(
            line_number=line_number,
            timestamp=self._timestamp(match["time"]),
            source=self.source,
            action=action,
            src_ip=details.get("ip"),
            user=details.get("user"),
            target=details.get("command") or match["message"],
            status=None,
            user_agent="",
            raw=line,
        )

    def _classify(self, process: str, message: str) -> tuple[str, dict[str, str]]:
        for action, pattern in self._MESSAGES:
            if action == Action.SUDO and process != "sudo":
                continue
            found = pattern.search(message)
            if found:
                return action, {key: value.strip() for key, value in found.groupdict().items()}
        return Action.OTHER, {}

    def _timestamp(self, text: str) -> datetime | None:
        try:
            if text[:4].isdigit():
                return datetime.fromisoformat(text)
            return datetime.strptime(f"{self._year} {' '.join(text.split())}", "%Y %b %d %H:%M:%S")
        except ValueError:
            return None
