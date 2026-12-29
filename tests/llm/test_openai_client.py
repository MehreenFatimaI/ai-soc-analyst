import json
from types import SimpleNamespace

import openai
import pytest
from pydantic import BaseModel

from socanalyst.llm import LlmError, RateLimitError
from socanalyst.llm.openai_client import JSON_MODE, OpenAiCompatibleClient
from tests.llm.sdk_fakes import Recorder, http_response


class Verdict(BaseModel):
    verdict: str


def message(content=None, tool_calls=None):
    reply = SimpleNamespace(content=content, tool_calls=tool_calls)
    reply.model_dump = lambda exclude_none: {"role": "assistant", "content": content}
    return SimpleNamespace(choices=[SimpleNamespace(message=reply)])


def tool_call(name: str, arguments: dict):
    return SimpleNamespace(id=f"call_{name}", function=SimpleNamespace(name=name, arguments=json.dumps(arguments)))


def client_with(*replies) -> tuple[OpenAiCompatibleClient, Recorder]:
    create = Recorder(*replies)
    sdk = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return OpenAiCompatibleClient("key", "test-model", "Groq", client=sdk), create


def top_ips(limit: int = 3) -> dict:
    """Most common source IPs."""
    return {"203.0.113.7": limit}


def test_generate_json_asks_for_the_schema():
    client, create = client_with(message('{"verdict": "true_positive"}'))

    assert client.generate_json("system", "prompt", Verdict) == '{"verdict": "true_positive"}'
    sent = create.calls[0]
    assert sent["model"] == "test-model"
    assert sent["response_format"]["json_schema"]["schema"]["required"] == ["verdict"]


def test_json_mode_puts_the_schema_in_the_prompt():
    create = Recorder(message('{"verdict": "x"}'))
    sdk = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    client = OpenAiCompatibleClient("key", "test-model", "NVIDIA", client=sdk, json_options=JSON_MODE)

    client.generate_json("system", "prompt", Verdict)

    sent = create.calls[0]
    assert sent["response_format"] == {"type": "json_object"}
    assert '"verdict"' in sent["messages"][0]["content"]


def test_chat_runs_tools_then_answers():
    client, create = client_with(message(tool_calls=[tool_call("top_ips", {"limit": 2})]),
                                 message("203.0.113.7 is the busiest IP."))
    chat = client.start_chat("system", [top_ips])

    assert chat.send("Who is busiest?") == "203.0.113.7 is the busiest IP."
    tool_turn = create.calls[1]["messages"][-1]
    assert tool_turn == {"role": "tool", "tool_call_id": "call_top_ips", "content": '{"203.0.113.7": 2}'}
    assert create.calls[0]["tools"][0]["function"]["name"] == "top_ips"


def test_failed_turn_leaves_history_unchanged():
    limit = openai.RateLimitError("slow down", response=http_response(429), body=None)
    client, create = client_with(limit, message("Fine now."))
    chat = client.start_chat("system", [top_ips])

    with pytest.raises(RateLimitError, match="Groq rate limit"):
        chat.send("first")
    chat.send("second")

    assert [m["content"] for m in create.calls[1]["messages"]] == ["system", "second"]


def test_endless_tool_calls_stop():
    calls = [message(tool_calls=[tool_call("top_ips", {})]) for _ in range(2)]
    client, _ = client_with(*calls)
    client.max_tool_rounds = 2

    with pytest.raises(LlmError, match="kept calling tools"):
        client.start_chat("system", [top_ips]).send("loop")


def test_bad_key_and_network_errors_are_explained():
    bad_key = openai.AuthenticationError("bad key", response=http_response(401), body=None)
    offline = openai.APIConnectionError(request=http_response(500).request)
    client, _ = client_with(bad_key, offline)

    with pytest.raises(LlmError, match="rejected the API key"):
        client.generate_json("s", "p", Verdict)
    with pytest.raises(LlmError, match="Could not reach Groq"):
        client.generate_json("s", "p", Verdict)
