from collections.abc import Callable

from pydantic import BaseModel

from socanalyst.llm.errors import LlmError, RateLimitError
from socanalyst.llm.tool_box import ToolBox

# If Claude declines a request (security logs can look like attack instructions), the API retries it on a
# fallback model it picks by refusal category, inside the same call.
FALLBACK_BETA = "server-side-fallback-2026-07-01"
MAX_TOKENS = 16000


class ClaudeClient:
    """Talks to Claude through the official Anthropic SDK, which retries transient errors itself."""

    def __init__(self, api_key: str, model: str = "claude-opus-5-6", effort: str = "medium",
                 max_tool_rounds: int = 8, client=None) -> None:
        if client is None:
            import anthropic

            client = anthropic.Anthropic(api_key=api_key, max_retries=3)
        self._client = client
        self._model = model
        self._effort = effort
        self.max_tool_rounds = max_tool_rounds

    def generate_json(self, system: str, prompt: str, schema: type[BaseModel]) -> str:
        response = self.call(lambda options: self._client.beta.messages.parse(
            system=system, messages=[{"role": "user", "content": prompt}], output_format=schema, **options))
        if response.stop_reason != "end_turn":
            raise LlmError(stop_message(response.stop_reason))
        return last_text(response)

    def create_message(self, system: str, messages: list[dict], tools: list[dict]):
        return self.call(lambda options: self._client.beta.messages.create(
            system=system, messages=messages, tools=tools, **options))

    def start_chat(self, system: str, tools: list[Callable]) -> "ClaudeChat":
        return ClaudeChat(self, system, ToolBox(tools))

    def call(self, request: Callable):
        import anthropic

        options = {"model": self._model, "max_tokens": MAX_TOKENS, "output_config": {"effort": self._effort},
                   "betas": [FALLBACK_BETA], "fallbacks": "default"}
        try:
            return request(options)
        except anthropic.RateLimitError as error:
            raise RateLimitError("Claude rate limit reached. Wait a minute and try again.") from error
        except anthropic.AuthenticationError as error:
            raise LlmError("Claude rejected the API key. Check ANTHROPIC_API_KEY in the .env file.") from error
        except anthropic.APIConnectionError as error:
            raise LlmError("Could not reach Claude. Check the internet connection.") from error
        except anthropic.APIStatusError as error:
            raise LlmError(f"Claude request failed ({error.status_code}): {error.message}") from error
        except ValueError as error:
            raise LlmError(f"Claude returned output that does not match the schema: {error}") from error


class ClaudeChat:
    """A multi-turn chat that runs Claude's tool calls until it gives a text answer."""

    def __init__(self, client: ClaudeClient, system: str, tools: ToolBox) -> None:
        self._client = client
        self._system = system
        self._tools = tools
        self._messages: list[dict] = []
        self._definitions = [{"name": s.name, "description": s.description, "input_schema": s.parameters}
                             for s in tools.specs]

    def send(self, message: str) -> str:
        start = len(self._messages)
        try:
            return self._turn(message)
        except LlmError:
            # A failed turn leaves the history as it was, so the next question starts clean.
            del self._messages[start:]
            raise

    def _turn(self, message: str) -> str:
        self._messages.append({"role": "user", "content": message})
        for _ in range(self._client.max_tool_rounds):
            response = self._client.create_message(self._system, self._messages, self._definitions)
            if response.stop_reason not in ("tool_use", "end_turn"):
                raise LlmError(stop_message(response.stop_reason))
            self._messages.append({"role": "assistant", "content": response.content})
            if response.stop_reason == "end_turn":
                return last_text(response)
            results = []
            for block in response.content:
                if block.type == "tool_use":
                    text, failed = self._tools.run(block.name, block.input)
                    results.append({"type": "tool_result", "tool_use_id": block.id, "content": text,
                                    "is_error": failed})
            self._messages.append({"role": "user", "content": results})
        raise LlmError("Claude kept calling tools without answering. Ask a narrower question.")

def last_text(response) -> str:
    texts = [block.text for block in response.content if block.type == "text"]
    return texts[-1] if texts else ""


def stop_message(stop_reason: str) -> str:
    if stop_reason == "refusal":
        return "Claude declined to answer this request."
    if stop_reason == "max_tokens":
        return "Claude's answer was cut off. Try a narrower question."
    return f"Claude stopped without a usable answer ({stop_reason})."
