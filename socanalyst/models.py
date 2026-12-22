from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum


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


class Severity(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass(frozen=True)
class Alert:
    """One detection: which rule fired, against which source, on which log lines, and why."""

    rule_id: str
    title: str
    severity: Severity
    technique: str
    src_ip: str | None
    line_numbers: tuple[int, ...]
    first_seen: datetime | None
    last_seen: datetime | None
    reason: str
    users: tuple[str, ...] = ()


@dataclass(frozen=True)
class Incident:
    """Related alerts that together tell the story of one attack."""

    incident_id: str
    title: str
    severity: Severity
    src_ips: tuple[str, ...]
    users: tuple[str, ...]
    tactics: tuple[str, ...]
    alerts: tuple[Alert, ...]
    first_seen: datetime | None
    last_seen: datetime | None
