from datetime import datetime

import pytest

from socanalyst.models import Action
from socanalyst.parsers import AuthLogParser


@pytest.fixture
def parser() -> AuthLogParser:
    return AuthLogParser(year=2026)


@pytest.mark.parametrize(
    "line, action, user, ip",
    [
        ("Dec 22 10:00:01 web01 sshd[811]: Failed password for root from 45.9.20.11 port 52144 ssh2",
         Action.LOGIN_FAILED, "root", "45.9.20.11"),
        ("Dec 22 10:00:02 web01 sshd[812]: Failed password for invalid user oracle from 45.9.20.11 port 52150 ssh2",
         Action.LOGIN_FAILED, "oracle", "45.9.20.11"),
        ("Dec 22 10:00:03 web01 sshd[813]: Invalid user test from 45.9.20.11 port 52160",
         Action.INVALID_USER, "test", "45.9.20.11"),
        ("Dec 22 10:05:00 web01 sshd[900]: Accepted password for ali from 45.9.20.11 port 52200 ssh2",
         Action.LOGIN_SUCCESS, "ali", "45.9.20.11"),
        ("Dec 22 10:06:00 web01 sshd[901]: Accepted publickey for deploy from 10.0.0.4 port 40022 ssh2",
         Action.LOGIN_SUCCESS, "deploy", "10.0.0.4"),
    ],
)
def test_classifies_ssh_messages(parser, line, action, user, ip):
    event = parser.parse(line, 1)

    assert (event.action, event.user, event.src_ip, event.source) == (action, user, ip, "auth")


def test_parses_sudo_command(parser):
    line = "Dec 22 10:07:15 web01 sudo:      ali : TTY=pts/0 ; PWD=/home/ali ; USER=root ; COMMAND=/bin/bash"

    event = parser.parse(line, 3)

    assert event.action == Action.SUDO
    assert event.user == "ali"
    assert event.target == "/bin/bash"
    assert event.src_ip is None


def test_syslog_timestamp_uses_given_year(parser):
    event = parser.parse("Dec  2 09:05:07 web01 sshd[1]: Connection closed by 10.0.0.4 port 22", 1)

    assert event.timestamp == datetime(2026, 12, 2, 9, 5, 7)
    assert event.action == Action.OTHER


def test_parses_iso_timestamp(parser):
    line = "2026-12-22T10:00:01.123456+05:00 web01 sshd[811]: Failed password for root from 45.9.20.11 port 1 ssh2"

    event = parser.parse(line, 1)

    assert event.timestamp.year == 2026
    assert event.timestamp.utcoffset().total_seconds() == 5 * 3600
    assert event.action == Action.LOGIN_FAILED


def test_sudo_pattern_ignored_for_other_processes(parser):
    line = "Dec 22 10:07:15 web01 cron[5]: ali : CMD COMMAND=/usr/bin/backup"

    assert parser.parse(line, 1).action == Action.OTHER


def test_rejects_web_log_lines(parser):
    assert parser.parse('10.0.0.5 - - [22/Dec/2026:10:00:00 +0000] "GET / HTTP/1.1" 200 10', 1) is None
