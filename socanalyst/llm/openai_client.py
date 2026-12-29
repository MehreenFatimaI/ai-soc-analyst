import json
from collections.abc import Callable

from pydantic import BaseModel

from socanalyst.llm.errors import LlmError, RateLimitError
from socanalyst.llm.tool_box import ToolBox

GROQ_BASE_URL = "https://api.groq.com/openai/v1"

# Not every model behind these providers accepts a JSON schema, so it goes into the prompt instead.
# Thinking is off where a provider allows it, because it can take longer than the website waits.
JSON_MODE = {"response_format": {"type": "json_object"}}
NVIDIA_JSON_MODE = {**JSON_MODE, "extra_body": {"chat_template_kwargs": {"enable_thinking": False}}}
OPENROUTER_JSON_MODE = {**JSON_MODE, "extra_body": {"reasoning": {"enabled": False}}}

ENDPOINTS: dict[str, tuple[str, dict | None]] = {
    "groq": (GROQ_BASE_URL, None),
    "nvidia": ("https://integrate.api.nvidia.com/v1", NVIDIA_JSON_MODE),
    "mistral": ("https://api.mistral.ai/v1", JSON_MODE),
    "openrouter": ("https://openrouter.ai/api/v1", OPENROUTER_JSON_MODE),
}


class OpenAiCompatibleClient:
    """Talks to OpenAI, or to a provider with an OpenAI-compatible endpoint. The SDK retries transient errors."""

    def __init__(self, api_key: str, model: str, provider: str = "OpenAI", base_url: str | None = None,
                 max_tool_rounds: int = 8, client=None, json_options: dict | None = None) -> None:
        if client is None:
            from openai import OpenAI

            client = OpenAI(api_key=api_key, base_url=base_url, max_retries=3)
        self._client = client
        self._model = model
        self._provider = provider
        self._json_options = json_options
        self.max_tool_rounds = max_tool_rounds

    def generate_json(self, system: str, prompt: str, schema: type[BaseModel]) -> str:
        if self._json_options:
            system += f"\n\nThe JSON schema of your answer:\n{json.dumps(schema.model_json_schema())}"
            return self._ask_json(system, prompt, self._json_options)
        response_format = {"type": "json_schema",
                           "json_schema": {"name": schema.__name__, "schema": schema.model_json_schema()}}
        return self._ask_json(system, prompt, {"response_format": response_format})

    def _ask_json(self, system: str, prompt: str, options: dict) -> str:
        response = self.complete([{"role": "system", "content": system}, {"role": "user", "content": prompt}],
                                 **options)
        return response.choices[0].message.content or ""

    def start_chat(self, system: str, tools: list[Callable]) -> "OpenAiChat":
        return OpenAiChat(self, system, ToolBox(tools))

    def complete(self, messages: list[dict], **options):
        import openai

        try:
            return self._client.chat.completions.create(model=self._model, messages=messages, **options)
        except openai.RateLimitError as error:
            raise RateLimitError(f"{self._provider} rate limit or credit limit reached. Wait and try again, "
                                 "or check the account's API billing.") from error
        except openai.AuthenticationError as error:
            raise LlmError(f"{self._provider} rejected the API key. Check it in the .env file.") from error
        except openai.APIConnectionError as error:
            raise LlmError(f"Could not reach {self._provider}. Check the internet connection.") from error
        except openai.APIStatusError as error:
            raise LlmError(f"{self._provider} request failed ({error.status_code}): {error.message}") from error


class OpenAiChat:
    """A multi-turn chat that runs the model's tool calls until it gives a text answer."""

    def __init__(self, client: OpenAiCompatibleClient, system: str, tools: ToolBox) -> None:
        self._client = client
        self._tools = tools
        self._messages: list[dict] = [{"role": "system", "content": system}]
        self._definitions = [{"type": "function", "function": {"name": s.name, "description": s.description,
                                                               "parameters": s.parameters}}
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
            reply = self._client.complete(self._messages, tools=self._definitions).choices[0].message
            self._messages.append(reply.model_dump(exclude_none=True))
            if not reply.tool_calls:
                return reply.content or ""
            for call in reply.tool_calls:
                result, _ = self._tools.run(call.function.name, call.function.arguments)
                self._messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
        raise LlmError("The model kept calling tools without answering. Ask a narrower question.")
