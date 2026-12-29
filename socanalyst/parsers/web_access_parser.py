import re
from datetime import datetime

from socanalyst.models import Action, LogEvent
from socanalyst.parsers.base import LogParser


class WebAccessParser(LogParser):
    """Parses the combined access log format used by nginx and Apache."""

    source = "web"

    # Apache writes a quote inside a field as \", so an escaped quote must not end the field.
    _QUOTED = r'(?:[^"\\]|\\.)*'
    _LINE = re.compile(
        r'^(?P<ip>\S+) \S+ (?P<user>\S+) \[(?P<time>[^\]]+)\] '
        rf'"(?P<request>{_QUOTED})" (?P<status>\d{{3}}) \S+'
        rf'(?: "(?P<referrer>{_QUOTED})" "(?P<agent>{_QUOTED})")?'
    )

    def parse(self, line: str, line_number: int) -> LogEvent | None:
        match = self._LINE.match(line)
        if not match:
            return None
        user = match["user"]
        return LogEvent(
            line_number=line_number,
            timestamp=self._timestamp(match["time"]),
            source=self.source,
            action=Action.WEB_REQUEST,
            src_ip=match["ip"],
            user=None if user == "-" else user,
            target=match["request"],
            status=int(match["status"]),
            user_agent=match["agent"] or "",
            raw=line,
        )

    @staticmethod
    def _timestamp(text: str) -> datetime | None:
        try:
            return datetime.strptime(text, "%d/%b/%Y:%H:%M:%S %z")
        except ValueError:
            return None
