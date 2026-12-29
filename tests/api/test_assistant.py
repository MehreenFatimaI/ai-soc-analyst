import json

import pytest
from fastapi.testclient import TestClient

from socanalyst.api.app import create_app
from socanalyst.api.assistant import AiService
from socanalyst.llm import LlmError, ModelCatalog, ModelChoice, RateLimitError
from socanalyst.privacy import Redactor
from tests.analyzer.fakes import FakeModel

ALERT = {"id": "A1", "rule_id": "D1", "title": "Brute-force login attempt", "severity": "medium", "technique": "T1110",
         "src_ip": "198.51.100.23", "users": ["ali"], "lines": "26-33", "reason": "8 failed logins",
         "evidence": [{"line": 26, "text": "Failed password for ali"}]}
ANSWER = json.dumps({"answer": "Block the address.", "steps": ["Block 198.51.100.23."]})


class FailingModel:
    def __init__(self, error: Exception) -> None:
        self._error = error

    def generate_json(self, system, prompt, schema):
        raise self._error


@pytest.fixture
def client_with(monkeypatch):
    def build(model) -> TestClient:
        monkeypatch.setattr(ModelChoice, "create", lambda self: model)
        catalog = ModelCatalog.from_environment({"GROQ_API_KEY": "secret-key", "NVIDIA_API_KEY": "secret-key"})
        return TestClient(create_app(ai=AiService(catalog, Redactor())))

    return build


def test_models_are_listed_without_their_keys(client_with):
    response = client_with(FakeModel()).get("/v1/models")

    assert [model["name"] for model in response.json()] == ["groq", "nvidia"]
    assert "secret-key" not in response.text


def test_review(client_with):
    finding = {"alert_id": "A1", "verdict": "true_positive", "severity": "high", "reason": "Many tries.",
               "steps": ["Block it."]}
    client = client_with(FakeModel(json.dumps({"summary": "An attack.", "findings": [finding]})))

    response = client.post("/v1/reviews", json={"model": "groq", "alerts": [ALERT]})

    assert response.json() == {"summary": "An attack.", "findings": [finding]}


def test_answer(client_with):
    request = {"model": "nvidia", "alert": ALERT, "question": "How do I fix this?"}

    assert client_with(FakeModel(ANSWER)).post("/v1/answers", json=request).json() == json.loads(ANSWER)


@pytest.mark.parametrize(("error", "status"), [(RateLimitError("log text"), 429), (LlmError("log text"), 502)])
def test_provider_errors_hide_their_details(client_with, error, status):
    request = {"model": "groq", "alert": ALERT, "question": "Why?"}
    response = client_with(FailingModel(error)).post("/v1/answers", json=request)

    assert response.status_code == status
    assert "log text" not in response.text


@pytest.mark.parametrize(("change", "status"), [({"model": "openai"}, 404), ({"question": ""}, 422),
                                                ({"question": "x" * 501}, 422)])
def test_bad_requests_are_refused(client_with, change, status):
    request = {"model": "groq", "alert": ALERT, "question": "Why?", **change}

    assert client_with(FakeModel()).post("/v1/answers", json=request).status_code == status


def test_too_many_alerts_are_refused(client_with):
    response = client_with(FakeModel()).post("/v1/reviews", json={"model": "groq", "alerts": [ALERT] * 21})

    assert response.status_code == 422
