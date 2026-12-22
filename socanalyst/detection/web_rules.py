import re
from urllib.parse import unquote_plus

from socanalyst.detection.base import EventRule
from socanalyst.models import LogEvent, Severity


def decoded_request(event: LogEvent) -> str:
    """Attackers often URL-encode payloads once or twice, so decode twice before matching."""
    text = event.target
    for _ in range(2):
        text = unquote_plus(text)
    return text


class WebPayloadRule(EventRule):
    """Matches attack payloads inside the decoded request line of web logs."""

    _PATTERNS: list[re.Pattern] = []

    def matches(self, event: LogEvent) -> bool:
        if event.source != "web":
            return False
        request = decoded_request(event)
        return any(pattern.search(request) for pattern in self._PATTERNS)


def _compile(*patterns: str) -> list[re.Pattern]:
    return [re.compile(pattern, re.IGNORECASE) for pattern in patterns]


class SqlInjection(WebPayloadRule):
    rule_id, title, severity, technique = "D2", "SQL injection attempt", Severity.HIGH, "T1190"
    reason = "SQL injection payload in the request"
    _PATTERNS = _compile(
        r"'\s*(or|and)\s+'?\w+'?\s*=\s*'?\w+",
        r"\bunion\b(\s|/\*.*?\*/)+(all\s+)?select\b",
        # Plain "select ... from" is normal English, so it only counts after a quote or inside brackets.
        r"['\"(]\s*;?\s*select\b.+\bfrom\b",
        r"\b(sleep|benchmark|extractvalue|updatexml)\s*\(",
        r"\bwaitfor\s+delay\b",
        r";\s*(drop|delete|insert|update)\s",
        r"information_schema|@@version",
        r"'\s*(--|#)",
    )


class PathTraversal(WebPayloadRule):
    rule_id, title, severity, technique = "D3", "Path traversal attempt", Severity.HIGH, "T1190"
    reason = "Request tries to read files outside the web root"
    _PATTERNS = _compile(r"\.\./", r"\.\.\\", r"/etc/(passwd|shadow)", r"win\.ini", r"/proc/self/environ")


class CommandInjection(WebPayloadRule):
    rule_id, title, severity, technique = "D4", "Command injection attempt", Severity.HIGH, "T1190"
    reason = "Request tries to run shell commands on the server"
    _PATTERNS = _compile(
        r"[;|&`]\s*(cat|id|whoami|uname|wget|curl|nc|bash|sh|ping)\b",
        r"\$\(\s*\w+",
    )


class CrossSiteScripting(WebPayloadRule):
    rule_id, title, severity, technique = "D5", "Cross-site scripting attempt", Severity.MEDIUM, "T1190"
    reason = "Request carries a script payload"
    _PATTERNS = _compile(r"<\s*script", r"javascript:", r"\bon(error|load|mouseover)\s*=", r"\balert\s*\(")


class SensitiveFileProbe(WebPayloadRule):
    rule_id, title, severity, technique = "D6", "Sensitive file probe", Severity.MEDIUM, "T1595.003"
    reason = "Request looks for secret or configuration files"
    _PATTERNS = _compile(
        r"/\.(env|git/|svn/|htpasswd|ds_store)",
        r"/(wp-config\.php|phpinfo\.php|server-status|id_rsa)",
        r"/[\w-]*backup[\w-]*\.(sql|zip|tar\.gz)|/database\.sql",
    )


class AttackToolUserAgent(EventRule):
    rule_id, title, severity, technique = "D7", "Attack tool detected", Severity.MEDIUM, "T1595.002"
    reason = "User-agent belongs to a known attack or scanning tool"
    _TOOLS = re.compile(r"sqlmap|nikto|nmap|masscan|gobuster|dirbuster|wpscan|hydra|nuclei|zgrab|acunetix", re.I)

    def matches(self, event: LogEvent) -> bool:
        return event.source == "web" and bool(self._TOOLS.search(event.user_agent))
