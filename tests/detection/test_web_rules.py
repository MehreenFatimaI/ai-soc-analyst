import pytest

from socanalyst.detection.web_rules import (
    AttackToolUserAgent,
    CommandInjection,
    CrossSiteScripting,
    PathTraversal,
    SensitiveFileProbe,
    SqlInjection,
    decoded_request,
)
from socanalyst.models import Severity
from tests.detection.events import auth, web

NORMAL_REQUESTS = [
    "GET / HTTP/1.1",
    "GET /products?category=shoes&page=2 HTTP/1.1",
    "GET /search?q=best+laptop+for+students HTTP/1.1",
    "POST /api/orders HTTP/1.1",
    "GET /static/css/site.css HTTP/1.1",
    "GET /blog/how-to-select-a-database HTTP/1.1",
    "GET /search?q=how+to+select+a+laptop+from+our+store HTTP/1.1",
    "GET /search?q=union+jack+t-shirt HTTP/1.1",
]


def test_decodes_double_url_encoding():
    assert decoded_request(web(1, "GET /?id=1%2527%2520OR%25201=1")) == "GET /?id=1' OR 1=1"


@pytest.mark.parametrize(
    "request_line",
    [
        "GET /products.php?id=1%27%20OR%201=1-- HTTP/1.1",
        "GET /item?id=1 UNION SELECT username,password FROM users HTTP/1.1",
        "GET /item?id=1 union/**/select null HTTP/1.1",
        "GET /item?id=1' AND SLEEP(5)-- HTTP/1.1",
        "GET /item?id=1;DROP TABLE users HTTP/1.1",
        "GET /item?id=1 and extractvalue(1,concat(0x7e,@@version)) HTTP/1.1",
        "GET /item?id=(SELECT password FROM users LIMIT 1) HTTP/1.1",
        "GET /item?name=x';SELECT name FROM sqlite_master-- HTTP/1.1",
    ],
)
def test_sql_injection(request_line):
    assert SqlInjection().matches(web(1, request_line))


@pytest.mark.parametrize(
    "rule, request_line",
    [
        (PathTraversal(), "GET /download?file=../../../../etc/passwd HTTP/1.1"),
        (PathTraversal(), "GET /download?file=..%5c..%5cwindows%5cwin.ini HTTP/1.1"),
        (CommandInjection(), "GET /ping?host=8.8.8.8;cat%20/etc/hosts HTTP/1.1"),
        (CommandInjection(), "GET /ping?host=$(whoami) HTTP/1.1"),
        (CrossSiteScripting(), "GET /search?q=%3Cscript%3Ealert(1)%3C/script%3E HTTP/1.1"),
        (CrossSiteScripting(), "GET /profile?name=<img src=x onerror=alert(1)> HTTP/1.1"),
        (SensitiveFileProbe(), "GET /.env HTTP/1.1"),
        (SensitiveFileProbe(), "GET /.git/config HTTP/1.1"),
        (SensitiveFileProbe(), "GET /wp-config.php HTTP/1.1"),
        (SensitiveFileProbe(), "GET /site-backup.zip HTTP/1.1"),
    ],
)
def test_web_attack_payloads(rule, request_line):
    assert rule.matches(web(1, request_line))


@pytest.mark.parametrize("rule", [SqlInjection(), PathTraversal(), CommandInjection(), CrossSiteScripting(),
                                  SensitiveFileProbe()])
@pytest.mark.parametrize("request_line", NORMAL_REQUESTS)
def test_normal_requests_raise_nothing(rule, request_line):
    assert not rule.matches(web(1, request_line))


def test_payload_rules_ignore_auth_logs():
    assert not SqlInjection().matches(auth(1, "other", target="' OR 1=1--"))


@pytest.mark.parametrize("agent", ["sqlmap/1.8#stable", "Mozilla/5.00 (Nikto/2.5.0)", "gobuster/3.6"])
def test_attack_tool_user_agent(agent):
    assert AttackToolUserAgent().matches(web(1, "GET / HTTP/1.1", agent=agent))


def test_normal_browser_is_not_an_attack_tool():
    agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"

    assert not AttackToolUserAgent().matches(web(1, "GET / HTTP/1.1", agent=agent))


def test_matches_from_one_ip_become_one_alert():
    events = [
        web(1, "GET /item?id=1' OR 1=1-- HTTP/1.1"),
        web(2, "GET / HTTP/1.1"),
        web(3, "GET /item?id=1 UNION SELECT 1 HTTP/1.1"),
        web(4, "GET /item?id=1' OR 'a'='a HTTP/1.1", ip="192.0.2.50"),
    ]

    alerts = SqlInjection().detect(events)

    assert [(a.src_ip, a.line_numbers) for a in alerts] == [("203.0.113.7", (1, 3)), ("192.0.2.50", (4,))]
    assert alerts[0].severity == Severity.HIGH
    assert alerts[0].technique == "T1190"
    assert alerts[0].reason == "SQL injection payload in the request: 2 line(s) from 203.0.113.7"
