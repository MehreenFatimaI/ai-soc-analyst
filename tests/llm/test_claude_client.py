from types import SimpleNamespace

import anthropic
import pytest
from pydantic import BaseModel

from socanalyst.llm import LlmError, RateLimitError
from socanalyst.llm.claude_client import FALLBACK_BETA, ClaudeClient
from tests.llm.sdk_fakes import Recorder, block, http_response


class Verdict(BaseModel):
    verdict: str


def reply(stop_reason: str, *content) -> SimpleNamespace:
    return SimpleNamespace(stop_reason=stop_reason, content=list(content))


def client_with(parse=(), create=()) -> tuple[ClaudeClient, Recorder, Recorder]:
    parse_recorder, create_recorder = Recorder(*parse), Recorder(*create)
    sdk = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(parse=parse_recorder,
                                                                        create=create_recorder)))
    return ClaudeClient("key", client=sdk), parse_recorder, create_recorder


def top_ips(limit: int = 3) -> dict:
    """Most common source IPs."""
    return {"203.0.113.7": limit}


def test_generate_json_uses_structured_output_and_fallbacks():
    answer = reply("end_turn", block("thinking", thinking=""), block("text", text='{"verdict": "x"}'))
    client, parse, _ = client_with(parse=[answer])

    assert client.generate_json("system", "prompt", Verdict) == '{"verdict": "x"}'
    sent = parse.calls[0]
    assert (sent["model"], sent["output_format"], sent["fallbacks"]) == ("claude-opus-5-6", Verdict, "default")
    assert sent["betas"] == [FALLBACK_BETA]
    assert sent["output_config"] == {"effort": "medium"}


@pytest.mark.parametrize(("stop", "message"), [("refusal", "declined"), ("max_tokens", "cut off"),
                                                ("schema_enforcement_failed", "without a usable answer")])
def test_unusable_stops_raise(stop, message):
    client, _, _ = client_with(parse=[reply(stop)])

    with pytest.raises(LlmError, match=message):
        client.generate_json("system", "prompt", Verdict)


def test_chat_runs_tools_then_answers():
    use = block("tool_use", id="toolu_1", name="top_ips", input={"limit": 2})
    client, _, create = client_with(create=[reply("tool_use", use), reply("end_turn", block("text", text="Done."))])

    assert client.start_chat("system", [top_ips]).send("Who?") == "Done."
    results = create.calls[1]["messages"][-1]["content"]
    assert results == [{"type": "tool_result", "tool_use_id": "toolu_1", "content": '{"203.0.113.7": 2}',
                        "is_error": False}]
    assert create.calls[0]["tools"][0]["input_schema"]["properties"]["limit"]["type"] == "integer"


def test_refusal_mid_chat_leaves_history_unchanged():
    use = block("tool_use", id="toolu_1", name="top_ips", input={})
    client, _, create = client_with(create=[reply("tool_use", use), reply("refusal"),
                                            reply("end_turn", block("text", text="Hi."))])
    chat = client.start_chat("system", [top_ips])

    with pytest.raises(LlmError, match="declined"):
        chat.send("first")
    chat.send("second")

    assert create.calls[2]["messages"] == [{"role": "user", "content": "second"}]


def test_sdk_errors_are_explained():
    limit = anthropic.RateLimitError("slow", response=http_response(429), body=None)
    bad_key = anthropic.AuthenticationError("bad", response=http_response(401), body=None)
    client, _, _ = client_with(parse=[limit, bad_key])

    with pytest.raises(RateLimitError):
        client.generate_json("s", "p", Verdict)
    with pytest.raises(LlmError, match="ANTHROPIC_API_KEY"):
        client.generate_json("s", "p", Verdict)
