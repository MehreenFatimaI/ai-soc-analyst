from collections.abc import Sequence
from dataclasses import dataclass
from html import escape

from socanalyst.analyzer import IncidentReport


@dataclass(frozen=True)
class Node:
    label: str
    active: bool = True


@dataclass(frozen=True)
class Layer:
    """One column of nodes. `links` holds (node here, node in the next layer) pairs; None connects them all."""

    title: str
    nodes: tuple[Node, ...]
    links: frozenset[tuple[int, int]] | None = None


class NetworkDiagram:
    """Draws layers of connected nodes, like a neural network, as an SVG image."""

    WIDTH = 1100
    TOP = 86
    ROW = 76
    RADIUS = 13
    MAX_LABEL = 27
    STYLE = """
      text { font-family: 'Source Sans Pro', 'Segoe UI', Arial, sans-serif; fill: #fff; text-anchor: middle }
      .title { font-size: 18px; font-weight: 700 }
      .label { font-size: 14px; paint-order: stroke; stroke: #0b1f3f; stroke-width: 5px }
      .edge { stroke: #5674a3; stroke-width: 1; fill: none }
      .active { stroke: #ff8a3d; stroke-width: 1.8; stroke-dasharray: 7 7; animation: flow 1.2s linear infinite }
      @keyframes flow { to { stroke-dashoffset: -14 } }
      @media (prefers-reduced-motion: reduce) { .active { animation: none } }"""

    def __init__(self, layers: Sequence[Layer]) -> None:
        self._layers = layers
        self._height = self.TOP + self.ROW * max(len(layer.nodes) for layer in layers)

    def svg(self) -> str:
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.WIDTH} {self._height}" '
            f'width="{self.WIDTH}" height="{self._height}"><style>{self.STYLE}</style>',
            f'<rect width="{self.WIDTH}" height="{self._height}" rx="12" fill="#0b1f3f"/>',
        ]
        for column in range(len(self._layers) - 1):
            parts.extend(self._edges(column))
        for column in range(len(self._layers)):
            parts.extend(self._nodes(column))
        return "".join([*parts, "</svg>"])

    def _position(self, column: int, row: int) -> tuple[float, float]:
        rows = len(self._layers[column].nodes)
        middle = self.TOP + (self._height - self.TOP) / 2
        x = self.WIDTH * (column + 0.5) / len(self._layers)
        return x, middle + (row - (rows - 1) / 2) * self.ROW - 14

    def _edges(self, column: int) -> list[str]:
        layer, following = self._layers[column], self._layers[column + 1]
        edges = []
        for i, start in enumerate(layer.nodes):
            for j, end in enumerate(following.nodes):
                if layer.links is not None and (i, j) not in layer.links:
                    continue
                (x1, y1), (x2, y2) = self._position(column, i), self._position(column + 1, j)
                style = "edge active" if start.active and end.active else "edge"
                edges.append(f'<path class="{style}" d="M{x1:.0f} {y1:.0f} {x2:.0f} {y2:.0f}"/>')
        return edges

    def _nodes(self, column: int) -> list[str]:
        layer = self._layers[column]
        x, _ = self._position(column, 0)
        parts = [f'<text class="title" x="{x:.0f}" y="38">{escape(layer.title)}</text>']
        for row, node in enumerate(layer.nodes):
            _, y = self._position(column, row)
            fill = "#ff8a3d" if node.active else "#0b1f3f"
            parts.append(
                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{self.RADIUS}" fill="{fill}" stroke="#fff" stroke-width="2"/>'
                f'<text class="label" x="{x:.0f}" y="{y + 33:.0f}">{escape(self._short(node.label))}</text>'
            )
        return parts

    def _short(self, label: str) -> str:
        return label if len(label) <= self.MAX_LABEL else label[: self.MAX_LABEL - 1] + "…"


def rag_overview() -> NetworkDiagram:
    """How retrieval-augmented generation works in this project, for the home page."""
    return NetworkDiagram([
        Layer("Alerts from your log", tuple(map(Node, (
            "Brute-force login", "SQL injection", "Root shell opened", "New admin account")))),
        Layer("ChromaDB vector search", tuple(map(Node, ("MITRE ATT&CK", "OWASP Top 10", "Response playbooks")))),
        Layer("AI model (one of)", tuple(map(Node, ("Gemini", "Groq", "OpenAI", "Claude")))),
        Layer("Checked answer", tuple(map(Node, ("What happened", "How serious it is", "What to do next")))),
    ])


def rag_trace(report: IncidentReport) -> NetworkDiagram:
    """The passages really retrieved for one incident; the ones the answer cites are active."""
    answer = report.assessment
    cited = {item.reference for item in [*answer.techniques, *answer.actions]}
    alerts = list(dict.fromkeys(alert.title for alert in report.incident.alerts))
    references = [passage.reference for passage in report.passages]
    links = frozenset(
        (alerts.index(title), references.index(reference))
        for title, reference in report.links if reference in references
    )
    return NetworkDiagram([
        Layer("Alerts", tuple(map(Node, alerts)), links),
        Layer("Found in ChromaDB", tuple(Node(reference, reference in cited) for reference in references)),
        Layer("AI model", (Node("Reads alerts and passages"),)),
        Layer("Answer", (Node("Verdict and summary"), Node(f"{len(answer.techniques)} techniques explained"),
                         Node(f"{len(answer.actions)} recommended actions"))),
    ])
