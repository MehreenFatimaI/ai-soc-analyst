import importlib
import sys

import pytest
from fastapi.testclient import TestClient

from socanalyst.api.app import create_app

KEY = "k" * 32
PATHS = [("GET", "/v1/models"), ("POST", "/v1/analyses"), ("POST", "/v1/reviews"), ("POST", "/v1/answers")]


@pytest.fixture
def load_hosted(monkeypatch):
    def load(key: str | None):
        monkeypatch.delenv("ANALYSIS_API_KEY", raising=False)
        if key is not None:
            monkeypatch.setenv("ANALYSIS_API_KEY", key)
        monkeypatch.delitem(sys.modules, "socanalyst.api.hosted", raising=False)
        return importlib.import_module("socanalyst.api.hosted").app

    return load


@pytest.mark.parametrize(("method", "path"), PATHS)
@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}, {"Authorization": KEY}])
def test_calls_without_the_key_are_refused(method, path, headers):
    client = TestClient(create_app(api_key=KEY))

    assert client.request(method, path, headers=headers).status_code == 401


def test_the_key_opens_the_api():
    client = TestClient(create_app(api_key=KEY), headers={"Authorization": f"Bearer {KEY}"})

    assert client.get("/v1/models").status_code == 200


def test_health_needs_no_key():
    assert TestClient(create_app(api_key=KEY)).get("/health").status_code == 200


def test_hosted_app_is_protected(load_hosted):
    assert TestClient(load_hosted(KEY)).get("/v1/models").status_code == 401


@pytest.mark.parametrize("key", [None, "", "  ", "short"])
def test_hosted_app_does_not_start_without_a_strong_key(load_hosted, key):
    with pytest.raises(RuntimeError):
        load_hosted(key)
