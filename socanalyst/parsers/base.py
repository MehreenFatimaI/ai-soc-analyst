from abc import ABC, abstractmethod

from socanalyst.models import LogEvent


class LogParser(ABC):
    """Turns one line of a specific log format into a LogEvent, or returns None when the line is not that format."""

    source: str

    @abstractmethod
    def parse(self, line: str, line_number: int) -> LogEvent | None: ...
