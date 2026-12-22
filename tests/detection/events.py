from datetime import datetime, timedelta

from socanalyst.models import Action, LogEvent

START = datetime(2026, 12, 22, 10, 0, 0)


def web(line: int, request: str, status: int = 200, ip: str = "203.0.113.7", agent: str = "Mozilla/5.0",
        seconds: float = 0) -> LogEvent:
    return LogEvent(line, START + timedelta(seconds=seconds), "web", Action.WEB_REQUEST, ip, None, request, status,
                    agent, "")


def auth(line: int, action: str, user: str = "root", ip: str | None = "198.51.100.23", target: str = "",
         seconds: float = 0) -> LogEvent:
    return LogEvent(line, START + timedelta(seconds=seconds), "auth", action, ip, user, target, None, "", "")


def failed_logins(count: int, ip: str = "198.51.100.23", every_seconds: float = 2, start_line: int = 1):
    return [auth(start_line + i, Action.LOGIN_FAILED, ip=ip, seconds=i * every_seconds) for i in range(count)]
