import pytest
from google.genai import errors

from socanalyst.llm import GeminiClient, LlmError, RateLimitError


def api_error(code: int) -> errors.APIError:
    return errors.APIError(code, {"error": {"message": "test", "status": "TEST"}})


class FlakyRequest:
    def __init__(self, *failures: int) -> None:
        self._failures = list(failures)
        self.calls = 0

    def __call__(self):
        self.calls += 1
        if self._failures:
            raise api_error(self._failures.pop(0))
        return "ok"


@pytest.fixture
def waits() -> list[float]:
    return []


@pytest.fixture
def client(waits) -> GeminiClient:
    return GeminiClient(api_key="test-key", attempts=3, backoff_seconds=1.0, sleep=waits.append)


def test_retries_rate_limits_and_server_errors(client, waits):
    request = FlakyRequest(429, 503)

    assert client.call_with_retry(request) == "ok"
    assert request.calls == 3
    assert waits == [1.0, 2.0]


def test_raises_rate_limit_error_after_last_attempt(client):
    with pytest.raises(RateLimitError):
        client.call_with_retry(FlakyRequest(429, 429, 429))


def test_does_not_retry_client_errors(client, waits):
    request = FlakyRequest(400)

    with pytest.raises(LlmError, match="400"):
        client.call_with_retry(request)
    assert request.calls == 1
    assert waits == []
