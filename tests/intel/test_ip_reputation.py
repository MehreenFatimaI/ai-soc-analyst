import pytest

from socanalyst.intel import IpReputationChecker, ThreatIntel


@pytest.fixture
def checker(tmp_path):
    (tmp_path / "scanners.txt").write_text("# comment\n203.0.113.7\n198.51.100.0/28  # a range\nnot-an-ip\n")
    (tmp_path / "v6.txt").write_text("2001:db8::/48\n")
    (tmp_path / "notes.md").write_text("203.0.113.9\n")
    return IpReputationChecker(ThreatIntel.load(str(tmp_path)))


def test_listed_ip_and_range(checker):
    assert checker.check("203.0.113.7").lists == ("scanners",)
    assert checker.check("198.51.100.5").listed
    assert not checker.check("198.51.100.20").listed


def test_only_txt_files_are_lists(checker):
    assert not checker.check("203.0.113.9").listed


def test_ipv6_ranges(checker):
    assert checker.check("2001:db8::1").lists == ("v6",)


@pytest.mark.parametrize(
    "ip, category",
    [("203.0.113.7", "documentation"), ("10.0.0.4", "private"), ("192.168.1.1", "private"),
     ("127.0.0.1", "loopback"), ("169.254.1.1", "link-local"), ("8.8.8.8", "public"),
     ("224.0.0.1", "reserved"), ("nonsense", "invalid")],
)
def test_categories(checker, ip, category):
    assert checker.check(ip).category == category


def test_internal_addresses(checker):
    assert checker.check("10.0.0.4").is_internal
    assert not checker.check("8.8.8.8").is_internal


def test_describe(checker):
    assert checker.check("203.0.113.7").describe() == "203.0.113.7 is a documentation address listed in: scanners"


def test_missing_folder_gives_empty_intel(tmp_path):
    intel = ThreatIntel.load(str(tmp_path / "missing"))

    assert intel.list_names == []
