from socanalyst.models import Action
from socanalyst.parsers import LogReader

MIXED_LOG = [
    '10.0.0.5 - - [22/Dec/2026:10:00:00 +0000] "GET / HTTP/1.1" 200 10 "-" "Mozilla/5.0"\n',
    "\n",
    "this line is not a log entry\n",
    "Dec 22 10:00:01 web01 sshd[811]: Failed password for root from 45.9.20.11 port 52144 ssh2\r\n",
]


def test_reads_mixed_formats_and_reports_skipped_lines():
    result = LogReader().read_lines(MIXED_LOG)

    assert [event.source for event in result.events] == ["web", "auth"]
    assert [event.line_number for event in result.events] == [1, 4]
    assert result.events[1].action == Action.LOGIN_FAILED
    assert result.events[1].raw.endswith("ssh2")
    assert result.skipped_lines == [3]


def test_reads_file_with_byte_order_mark(tmp_path):
    path = tmp_path / "auth.log"
    path.write_text("﻿" + MIXED_LOG[3], encoding="utf-8")

    result = LogReader().read_file(str(path))

    assert len(result.events) == 1
    assert result.skipped_lines == []


def test_empty_input_gives_empty_result():
    result = LogReader().read_lines([])

    assert result.events == []
    assert result.skipped_lines == []
