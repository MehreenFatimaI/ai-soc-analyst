import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from socanalyst.intel import IpReputationChecker
from socanalyst.models import Incident, Severity

BLOCK_IP = "block_ip"
LOCK_ACCOUNT = "lock_account"
# Techniques that mean the attacker controlled the account, not only targeted it.
ACCOUNT_TAKEOVER = ("T1078", "T1548", "T1136")
_SAFE_USERNAME = re.compile(r"^[a-z_][a-z0-9_.-]{0,31}$")


@dataclass(frozen=True)
class GuardAction:
    kind: str
    target: str
    incident_id: str
    severity: str
    reason: str

    @property
    def key(self) -> str:
        return f"{self.kind}:{self.target}"


@dataclass(frozen=True)
class GuardPlan:
    actions: tuple[GuardAction, ...]
    notes: tuple[str, ...]


class BlockPlanner:
    """Proposes containment actions for serious incidents. It never runs them: a person approves each one."""

    def __init__(self, reputation: IpReputationChecker, min_severity: Severity = Severity.HIGH,
                 allowlist: Iterable[str] = ()) -> None:
        self._reputation = reputation
        self._min_severity = min_severity
        self._allowlist = set(allowlist)

    def plan(self, incidents: Sequence[Incident]) -> GuardPlan:
        actions: dict[str, GuardAction] = {}
        notes: list[str] = []
        for incident in incidents:
            if incident.severity < self._min_severity:
                continue
            for action in [*self._ip_actions(incident, notes), *self._account_actions(incident, notes)]:
                actions.setdefault(action.key, action)
        return GuardPlan(tuple(actions.values()), tuple(dict.fromkeys(notes)))

    def _ip_actions(self, incident: Incident, notes: list[str]) -> list[GuardAction]:
        actions = []
        for ip in incident.src_ips:
            reputation = self._reputation.check(ip)
            if ip in self._allowlist:
                notes.append(f"{ip} ({incident.incident_id}) is on the allowlist, so it is not blocked.")
            elif reputation.is_internal or reputation.category in ("loopback", "invalid"):
                notes.append(f"{ip} ({incident.incident_id}) is a {reputation.category} address inside your "
                             "network; check that machine by hand instead of blocking it.")
            else:
                actions.append(GuardAction(BLOCK_IP, reputation.ip, incident.incident_id, incident.severity.name,
                                           incident.title))
        return actions

    @staticmethod
    def _account_actions(incident: Incident, notes: list[str]) -> list[GuardAction]:
        users = {user for alert in incident.alerts if alert.technique.startswith(ACCOUNT_TAKEOVER)
                 for user in alert.users}
        actions = []
        for user in sorted(users):
            if _SAFE_USERNAME.match(user):
                actions.append(GuardAction(LOCK_ACCOUNT, user, incident.incident_id, incident.severity.name,
                                           f"account {user} was used by the attacker"))
            else:
                notes.append(f"An account name in {incident.incident_id} has unusual characters; lock it by hand.")
        return actions
