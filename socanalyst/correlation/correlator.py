from collections.abc import Sequence

from socanalyst.correlation.tactics import in_kill_chain_order, tactic_of
from socanalyst.models import Alert, Incident, Severity


class _Groups:
    """Union-find: keeps track of which alerts have been joined into the same incident."""

    def __init__(self, size: int) -> None:
        self._parent = list(range(size))

    def join(self, first: int, second: int) -> None:
        self._parent[self.root(first)] = self.root(second)

    def root(self, item: int) -> int:
        while self._parent[item] != item:
            self._parent[item] = self._parent[self._parent[item]]
            item = self._parent[item]
        return item


class Correlator:
    """Joins related alerts into incidents.

    Alerts are related when they share a source IP, or when an alert without an IP (such as a sudo command)
    was raised for a user who earlier logged in through a suspicious login.
    """

    def __init__(self, login_rules: Sequence[str] = ("D9",), critical_tactic_count: int = 3) -> None:
        self._login_rules = set(login_rules)
        self._critical_tactic_count = critical_tactic_count

    def run(self, alerts: Sequence[Alert]) -> list[Incident]:
        groups = _Groups(len(alerts))
        self._join_by_ip(alerts, groups)
        self._join_by_login_user(alerts, groups)

        members: dict[int, list[Alert]] = {}
        for index, alert in enumerate(alerts):
            members.setdefault(groups.root(index), []).append(alert)
        ordered = sorted(members.values(), key=lambda group: min(a.line_numbers[0] for a in group))
        incidents = [self._incident(f"INC-{number:03d}", group) for number, group in enumerate(ordered, 1)]
        return sorted(incidents, key=lambda incident: -incident.severity)

    @staticmethod
    def _join_by_ip(alerts: Sequence[Alert], groups: _Groups) -> None:
        first_with_ip: dict[str, int] = {}
        for index, alert in enumerate(alerts):
            if alert.src_ip:
                groups.join(index, first_with_ip.setdefault(alert.src_ip, index))

    def _join_by_login_user(self, alerts: Sequence[Alert], groups: _Groups) -> None:
        logins = [(index, alert) for index, alert in enumerate(alerts) if alert.rule_id in self._login_rules]
        for index, alert in enumerate(alerts):
            if alert.src_ip:
                continue
            earlier = [
                login_index
                for login_index, login in logins
                if set(login.users) & set(alert.users) and login.line_numbers[-1] < alert.line_numbers[0]
            ]
            if earlier:
                groups.join(index, earlier[-1])

    def _incident(self, incident_id: str, alerts: list[Alert]) -> Incident:
        alerts = sorted(alerts, key=lambda alert: (alert.line_numbers[0], alert.line_numbers[-1]))
        tactics = in_kill_chain_order({tactic_of(alert.technique) for alert in alerts})
        src_ips = tuple(dict.fromkeys(alert.src_ip for alert in alerts if alert.src_ip))
        users = tuple(sorted({user for alert in alerts for user in alert.users}))
        return Incident(
            incident_id=incident_id,
            title=self._title(src_ips, users, tactics),
            severity=self._severity(alerts, tactics),
            src_ips=src_ips,
            users=users,
            tactics=tactics,
            alerts=tuple(alerts),
            # Alerts are in log order; web and auth timestamps cannot be compared directly.
            first_seen=alerts[0].first_seen,
            last_seen=max(alerts, key=lambda alert: alert.line_numbers[-1]).last_seen,
        )

    def _severity(self, alerts: list[Alert], tactics: tuple[str, ...]) -> Severity:
        worst = max(alert.severity for alert in alerts)
        if worst >= Severity.HIGH and len(tactics) >= self._critical_tactic_count:
            return Severity.CRITICAL
        return worst

    @staticmethod
    def _title(src_ips: tuple[str, ...], users: tuple[str, ...], tactics: tuple[str, ...]) -> str:
        actor = ", ".join(src_ips) if src_ips else "user " + ", ".join(users or ("unknown",))
        return f"{actor}: {' -> '.join(tactics)}"
