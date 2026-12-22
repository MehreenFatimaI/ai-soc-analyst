"""MITRE ATT&CK tactics in kill-chain order, and the tactic each technique used by the rules belongs to."""

TACTIC_ORDER = (
    "Reconnaissance",
    "Credential Access",
    "Initial Access",
    "Execution",
    "Privilege Escalation",
    "Persistence",
)

TECHNIQUE_TACTICS = {
    "T1595": "Reconnaissance",
    "T1110": "Credential Access",
    "T1190": "Initial Access",
    "T1078": "Initial Access",
    "T1059": "Execution",
    "T1548": "Privilege Escalation",
    "T1136": "Persistence",
}


def tactic_of(technique: str) -> str:
    """Sub-techniques such as T1595.003 share the tactic of their parent technique."""
    return TECHNIQUE_TACTICS.get(technique.split(".")[0], "Other")


def in_kill_chain_order(tactics: set[str]) -> tuple[str, ...]:
    return tuple(sorted(tactics, key=lambda t: TACTIC_ORDER.index(t) if t in TACTIC_ORDER else len(TACTIC_ORDER)))
