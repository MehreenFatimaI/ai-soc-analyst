import pathlib

import pytest
from fastapi.testclient import TestClient

from socanalyst.api import OverviewBuilder
from socanalyst.api.app import LogAnalysis, create_app
from socanalyst.pipeline import TriagePipeline
from socanalyst.privacy import Redactor

ROOT = pathlib.Path(__file__).resolve().parents[2]
SAMPLE = (ROOT / "samples" / "attack_scenario.log").read_bytes()


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_log_is_analysed(client):
    response = client.post("/v1/analyses", content=SAMPLE)

    assert response.status_code == 200
    overview = response.json()
    assert (overview["lines_read"], overview["alert_count"]) == (38, 9)
    assert [incident["severity"] for incident in overview["incidents"]] == ["critical", "high"]


@pytest.mark.parametrize("content", [b"", b"not a log\n", bytes(range(256))])
def test_unreadable_content_is_refused(client, content):
    assert client.post("/v1/analyses", content=content).status_code == 422


def test_large_log_is_refused():
    analysis = LogAnalysis(TriagePipeline(), OverviewBuilder(Redactor()), max_bytes=100)

    assert TestClient(create_app(analysis)).post("/v1/analyses", content=SAMPLE).status_code == 413


def test_secrets_in_the_log_are_not_returned(client):
    request = b"GET /?id=1%27%20OR%201=1--&password=hunter2 HTTP/1.1"
    line = b'203.0.113.9 - - [22/Dec/2026:10:00:00 +0500] "' + request + b'" 200 1 "-" "x"'

    response = client.post("/v1/analyses", content=line)

    assert response.json()["alert_count"] >= 1
    assert "hunter2" not in response.text
