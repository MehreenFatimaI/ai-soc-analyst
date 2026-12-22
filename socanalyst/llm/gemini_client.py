import time
from collections.abc import Callable

from pydantic import BaseModel

from socanalyst.llm.errors import LlmError, RateLimitError


class GeminiClient:
    """The only class that talks to the Gemini API. Retries rate limits and server errors with back-off."""

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-2.5-flash",
        attempts: int = 3,
        backoff_seconds: float = 4.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        # Imported here because the SDK is slow to import and not needed by the recorder or the rules.
        from google import genai

        self._client = genai.Client(api_key=api_key)
        self._model = model
        self._attempts = attempts
        self._backoff_seconds = backoff_seconds
        self._sleep = sleep

    def generate_json(self, system: str, prompt: str, schema: type[BaseModel]) -> str:
        from google.genai import types

        config = types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0,
        )
        response = self.call_with_retry(
            lambda: self._client.models.generate_content(model=self._model, contents=prompt, config=config)
        )
        return response.text or ""

    def start_chat(self, system: str, tools: list[Callable]) -> "GeminiChat":
        from google.genai import types

        config = types.GenerateContentConfig(system_instruction=system, tools=tools, temperature=0)
        return GeminiChat(self, self._client.chats.create(model=self._model, config=config))

    def call_with_retry(self, request: Callable):
        from google.genai import errors

        for attempt in range(1, self._attempts + 1):
            try:
                return request()
            except errors.APIError as error:
                retryable = error.code == 429 or (error.code or 0) >= 500
                if not retryable or attempt == self._attempts:
                    if error.code == 429:
                        raise RateLimitError("Gemini rate limit reached. Wait a minute and try again.") from error
                    raise LlmError(f"Gemini request failed ({error.code}): {error.message}") from error
                self._sleep(self._backoff_seconds * attempt)
        raise LlmError("Gemini request failed.")


class GeminiChat:
    """A multi-turn chat; the SDK calls the Python tool functions automatically."""

    def __init__(self, client: GeminiClient, chat) -> None:
        self._client = client
        self._chat = chat

    def send(self, message: str) -> str:
        response = self._client.call_with_retry(lambda: self._chat.send_message(message))
        return response.text or ""
