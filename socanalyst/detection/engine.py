from collections.abc import Sequence

from socanalyst.detection.auth_rules import AdminAccountChange, RootShellViaSudo
from socanalyst.detection.base import DetectionRule
from socanalyst.detection.burst_rules import BruteForce, LoginAfterBruteForce, WebScanning
from socanalyst.detection.web_rules import (
    AttackToolUserAgent,
    CommandInjection,
    CrossSiteScripting,
    PathTraversal,
    SensitiveFileProbe,
    SqlInjection,
)
from socanalyst.models import Alert, LogEvent


def default_rules() -> list[DetectionRule]:
    return [
        BruteForce(),
        SqlInjection(),
        PathTraversal(),
        CommandInjection(),
        CrossSiteScripting(),
        SensitiveFileProbe(),
        AttackToolUserAgent(),
        WebScanning(),
        LoginAfterBruteForce(),
        RootShellViaSudo(),
        AdminAccountChange(),
    ]


class DetectionEngine:
    """Runs every detection rule over a log and returns the alerts in log order, most severe first per line."""

    def __init__(self, rules: Sequence[DetectionRule] | None = None) -> None:
        self._rules = list(rules) if rules is not None else default_rules()

    def run(self, events: Sequence[LogEvent]) -> list[Alert]:
        alerts = [alert for rule in self._rules for alert in rule.detect(events)]
        return sorted(alerts, key=lambda alert: (alert.line_numbers[0], -alert.severity, alert.rule_id))
