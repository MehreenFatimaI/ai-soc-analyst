from socanalyst.correlation.tactics import in_kill_chain_order, tactic_of


def test_sub_technique_uses_parent_tactic():
    assert tactic_of("T1595.003") == "Reconnaissance"
    assert tactic_of("T1548.003") == "Privilege Escalation"


def test_unknown_technique_is_other():
    assert tactic_of("T9999") == "Other"


def test_kill_chain_order_puts_other_last():
    assert in_kill_chain_order({"Persistence", "Other", "Reconnaissance"}) == ("Reconnaissance", "Persistence", "Other")
