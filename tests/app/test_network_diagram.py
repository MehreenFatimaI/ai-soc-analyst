import xml.etree.ElementTree as ElementTree

from socanalyst.analyzer import IncidentAssessment, IncidentReport
from socanalyst.app.network_diagram import Layer, NetworkDiagram, Node, rag_overview, rag_trace
from socanalyst.knowledge import Passage
from socanalyst.models import Alert, Incident, Severity

SVG = "{http://www.w3.org/2000/svg}"


def edges(diagram: NetworkDiagram) -> list[str]:
    return [path.get("class") for path in ElementTree.fromstring(diagram.svg()).iter(f"{SVG}path")]


def passage(reference: str) -> Passage:
    return Passage(reference, "Title", "Source", "https://example.org", "Text")


def test_layers_are_fully_connected_by_default():
    diagram = NetworkDiagram([Layer("A", (Node("a"), Node("b"))), Layer("B", (Node("c"), Node("d"), Node("e")))])

    assert len(edges(diagram)) == 6


def test_labels_are_escaped_and_shortened():
    svg = NetworkDiagram([Layer("A", (Node("<script>alert(1)</script> and more"),)), Layer("B", (Node("b"),))]).svg()

    assert "<script>" not in svg
    assert "…" in svg


def test_overview_is_valid_svg():
    assert ElementTree.fromstring(rag_overview().svg()).tag == f"{SVG}svg"


def test_trace_draws_real_links_and_highlights_cited_passages():
    alert = Alert("D1", "Brute-force login attempt", Severity.MEDIUM, "T1110", None, (1,), None, None, "")
    incident = Incident("INC-001", "", Severity.HIGH, (), (), (), (alert,), None, None)
    assessment = IncidentAssessment(
        verdict="true_positive", severity="high", summary="", confidence=0.9, techniques=[],
        actions=[{"action": "Block", "priority": "immediate", "reference": "Playbook PB-01"}],
    )
    report = IncidentReport(incident, assessment, [passage("Playbook PB-01"), passage("OWASP A07")],
                            ((alert.title, "Playbook PB-01"), (alert.title, "OWASP A07")))

    styles = edges(rag_trace(report))

    assert styles[:2] == ["edge active", "edge"]
    assert len(styles) == 2 + 2 + 3
