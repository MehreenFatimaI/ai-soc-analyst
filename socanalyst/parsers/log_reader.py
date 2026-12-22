from collections.abc import Iterable, Sequence

from socanalyst.models import LogEvent, ParseResult
from socanalyst.parsers.auth_log_parser import AuthLogParser
from socanalyst.parsers.base import LogParser
from socanalyst.parsers.web_access_parser import WebAccessParser


class LogReader:
    """Reads log lines of any supported format. Lines no parser understands are skipped and reported."""

    def __init__(self, parsers: Sequence[LogParser] | None = None) -> None:
        self._parsers = list(parsers) if parsers is not None else [WebAccessParser(), AuthLogParser()]

    def read_lines(self, lines: Iterable[str]) -> ParseResult:
        events: list[LogEvent] = []
        skipped: list[int] = []
        for number, line in enumerate(lines, 1):
            line = line.rstrip("\r\n")
            if not line.strip():
                continue
            event = self._parse(line, number)
            if event:
                events.append(event)
            else:
                skipped.append(number)
        return ParseResult(events, skipped)

    def read_file(self, path: str) -> ParseResult:
        with open(path, encoding="utf-8-sig", errors="replace") as file:
            return self.read_lines(file)

    def _parse(self, line: str, number: int) -> LogEvent | None:
        for parser in self._parsers:
            event = parser.parse(line, number)
            if event:
                return event
        return None
