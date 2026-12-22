from dataclasses import dataclass
from datetime import datetime


class Action:
    """What a log line records. Detection rules match on these values."""

    WEB_REQUEST = "web_request"
    LOGIN_FAILED = "login_failed"
    LOGIN_SUCCESS = "login_success"
    INVALID_USER = "invalid_user"
    SUDO = "sudo"
    OTHER = "other"


@dataclass(frozen=True)
class LogEvent:
    """One parsed log line in a shape shared by every log format."""

    line_number: int
    timestamp: datetime | None
    source: str
    action: str
    src_ip: str | None
    user: str | None
    target: str
    status: int | None
    user_agent: str
    raw: str


@dataclass(frozen=True)
class ParseResult:
    events: list[LogEvent]
    skipped_lines: list[int]
