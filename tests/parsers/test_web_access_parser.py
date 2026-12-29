from datetime import datetime, timedelta, timezone

from socanalyst.models import Action
from socanalyst.parsers import WebAccessParser

LINE = (
    '203.0.113.7 - - [22/Dec/2026:10:15:32 +0500] "GET /products.php?id=1%27%20OR%201=1-- HTTP/1.1" 200 512 '
    '"-" "sqlmap/1.8#stable (https://sqlmap.org)"'
)


def test_parses_combined_log_line():
    event = WebAccessParser().parse(LINE, 7)

    assert event.line_number == 7
    assert event.source == "web"
    assert event.action == Action.WEB_REQUEST
    assert event.src_ip == "203.0.113.7"
    assert event.user is None
    assert event.target == "GET /products.php?id=1%27%20OR%201=1-- HTTP/1.1"
    assert event.status == 200
    assert event.user_agent.startswith("sqlmap/")
    assert event.timestamp == datetime(2026, 12, 22, 10, 15, 32, tzinfo=timezone(timedelta(hours=5)))
    assert event.raw == LINE


def test_parses_common_format_without_referrer_and_agent():
    event = WebAccessParser().parse('10.0.0.5 - admin [22/Dec/2026:10:00:00 +0000] "POST /login HTTP/1.1" 302 0', 1)

    assert event.user == "admin"
    assert event.status == 302
    assert event.user_agent == ""


def test_keeps_malformed_request_from_scanners():
    line = '198.51.100.9 - - [22/Dec/2026:10:00:00 +0000] "\\x16\\x03\\x01" 400 157 "-" "-"'

    event = WebAccessParser().parse(line, 1)

    assert event.status == 400
    assert event.target == "\\x16\\x03\\x01"


def test_bad_timestamp_gives_none_instead_of_failing():
    event = WebAccessParser().parse('10.0.0.5 - - [yesterday] "GET / HTTP/1.1" 200 10', 1)

    assert event.timestamp is None


def test_rejects_other_formats():
    assert WebAccessParser().parse("Dec 22 10:00:01 web01 sshd[811]: Accepted password for ali from 1.2.3.4", 1) is None


def test_escaped_quotes_do_not_hide_a_request():
    line = (r'203.0.113.7 - - [22/Dec/2026:10:00:00 +0000] "GET /?q=\" union select 1 HTTP/1.1" 200 5 '
            r'"http://a/\"b" "sqlmap \"x\" \\"')

    event = WebAccessParser().parse(line, 1)

    assert event.target == r'GET /?q=\" union select 1 HTTP/1.1'
    assert event.status == 200
    assert event.user_agent == r'sqlmap \"x\" \\'
