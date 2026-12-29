import pathlib
import shutil

import anyio
import pytest

from socanalyst.analyzer import AnalysisError
from socanalyst.analyzer.schemas import IncidentAssessment, IncidentReport
from socanalyst.intel import IpReputationChecker, ThreatIntel
from socanalyst.mcp_server import SocTools, build_server

SAMPLES = pathlib.Path(__file__).resolve().parents[2] / "samples"
CHECKER = IpReputationChecker(ThreatIntel({}))


@pytest.fixture
def log_dir(tmp_path):
    folder = tmp_path / "logs"
    (folder / "web").mkdir(parents=True)
    shutil.copy(SAMPLES / "attack_scenario.log", folder / "attack.log")
    shutil.copy(SAMPLES / "mixed_small.log", folder / "web" / "small.txt")
    (folder / "notes.md").write_text("not a log")
    (tmp_path / "secret.log").write_text("outside the folder")
    return folder


@pytest.fixture
def tools(log_dir):
    return SocTools(str(log_dir), CHECKER)


def test_lists_only_log_files(tools):
    assert tools.list_log_files() == ["attack.log", "web/small.txt"]


def test_open_log_returns_overview(tools):
    assert tools.open_log("attack.log")["incidents"] == 2
    assert tools.overview()["file"] == "attack.log"
    assert tools.list_incidents()[0]["id"] == "INC-002"
    assert tools.get_incident("INC-001")["alerts"]
    assert tools.search_events(user="ali", action="login_failed")["matches"] == 8
    assert tools.top_values("src_ip", 1) == {"203.0.113.7": 23}
    assert tools.get_lines(1, 1)[0].startswith("line 1:")


@pytest.mark.parametrize("name", ["../secret.log", "notes.md", "Z:/other-drive/secret.log",
                                  str(SAMPLES / "attack_scenario.log")])
def test_files_outside_the_folder_or_not_logs_are_refused(tools, name):
    with pytest.raises(ValueError, match="inside the server's log folder"):
        tools.open_log(name)


def test_missing_file(tools):
    with pytest.raises(ValueError, match="No log file"):
        tools.open_log("nope.log")


def test_tools_need_an_open_log(tools):
    with pytest.raises(ValueError, match="No log is open"):
        tools.list_incidents()


def test_check_ip_works_without_a_log(tools):
    assert tools.check_ip("10.0.0.4") == {"ip": "10.0.0.4", "category": "private", "blocklists": []}


def test_containment_is_only_proposed(tools):
    tools.open_log("attack.log")

    plan = tools.propose_containment("high")

    assert plan["applied"] is False
    assert len(plan["actions"]) == 3
    with pytest.raises(ValueError, match="min_severity"):
        tools.propose_containment("extreme")


def test_analyse_needs_the_ai(tools):
    tools.open_log("attack.log")

    with pytest.raises(ValueError, match="AI analyst is off"):
        tools.analyse_incident("INC-001")


class FakeAnalyst:
    def __init__(self, fail=False):
        self.fail = fail

    def analyse(self, incident, events):
        if self.fail:
            raise AnalysisError("invalid twice")
        assessment = IncidentAssessment(verdict="true_positive", severity="high", summary="s", techniques=[],
                                        actions=[], confidence=0.8)
        return IncidentReport(incident, assessment, [])


def test_analyse_returns_the_assessment(log_dir):
    tools = SocTools(str(log_dir), CHECKER, analyst=lambda: FakeAnalyst())
    tools.open_log("attack.log")

    assert tools.analyse_incident("inc-001")["verdict"] == "true_positive"
    with pytest.raises(ValueError, match="No incident"):
        tools.analyse_incident("INC-009")


def test_analyse_errors_are_reported(log_dir):
    tools = SocTools(str(log_dir), CHECKER, analyst=lambda: FakeAnalyst(fail=True))
    tools.open_log("attack.log")

    with pytest.raises(ValueError, match="AI analysis unavailable"):
        tools.analyse_incident("INC-001")


def test_server_marks_local_tools_read_only(tools):
    listed = {tool.name: tool for tool in anyio.run(build_server(tools).list_tools)}

    assert listed["open_log"].annotations.read_only_hint is True
    assert listed["open_log"].annotations.open_world_hint is False
    assert listed["analyse_incident"].annotations.open_world_hint is True
    assert "a person must approve" in listed["propose_containment"].description
