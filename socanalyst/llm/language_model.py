from collections.abc import Callable
from typing import Protocol

from pydantic import BaseModel


class ChatSession(Protocol):
    def send(self, message: str) -> str: ...


class LanguageModel(Protocol):
    """What the analyst and the log chat need from a model; GeminiClient implements it and tests fake it."""

    def generate_json(self, system: str, prompt: str, schema: type[BaseModel]) -> str: ...

    def start_chat(self, system: str, tools: list[Callable]) -> ChatSession: ...
