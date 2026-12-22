import ipaddress
import pathlib
import re

from socanalyst.evaluation import GoldenSet, GoldenSetBuilder

GOLDEN_DIR = pathlib.Path(__file__).resolve().parents[2] / "eval" / "golden"
DOCUMENTATION_RANGES = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24",
                                                          "10.0.0.0/8")]


def test_committed_files_match_the_builder():
    assert GoldenSet.load(str(GOLDEN_DIR)) == GoldenSetBuilder().build()


def test_write_and_load_round_trip(tmp_path):
    scenarios = GoldenSetBuilder().build()

    GoldenSet.write(str(tmp_path), scenarios)

    assert GoldenSet.load(str(tmp_path)) == scenarios


def test_names_are_unique_and_benign_cases_exist():
    scenarios = GoldenSetBuilder().build()

    assert len({s.name for s in scenarios}) == len(scenarios)
    assert sum(s.is_benign for s in scenarios) >= 4


def test_every_rule_is_covered_by_a_scenario():
    covered = set().union(*(s.expected_rules for s in GoldenSetBuilder().build()))

    assert covered == {f"D{n}" for n in range(1, 12)}


def test_logs_only_use_documentation_or_private_addresses():
    for scenario in GoldenSetBuilder().build():
        for ip in re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "\n".join(scenario.lines)):
            if ip == "127.0.0.1":
                continue
            assert any(ipaddress.ip_address(ip) in net for net in DOCUMENTATION_RANGES), (scenario.name, ip)
