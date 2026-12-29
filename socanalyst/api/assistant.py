import logging
from collections.abc import Callable

from fastapi import HTTPException
from pydantic import BaseModel, Field

from socanalyst.assistant import AlertAssistant, AlertInput, AlertReview, AssistantError, ShortAnswer, Turn
from socanalyst.llm import LlmError, ModelCatalog, RateLimitError
from socanalyst.privacy import Redactor

MAX_ALERTS = 20
MAX_QUESTION_CHARS = 500
MAX_TURNS = 4

logger = logging.getLogger(__name__)


class ReviewRequest(BaseModel):
    model: str
    alerts: list[AlertInput] = Field(min_length=1, max_length=MAX_ALERTS)


class AnswerRequest(BaseModel):
    model: str
    alert: AlertInput
    question: str = Field(min_length=1, max_length=MAX_QUESTION_CHARS)
    history: list[Turn] = Field(default=[], max_length=MAX_TURNS)


class AiService:
    """Answers the website's AI requests with the provider the user chose."""

    def __init__(self, catalog: ModelCatalog, redactor: Redactor) -> None:
        self._catalog = catalog
        self._redactor = redactor
        self._assistants: dict[str, AlertAssistant] = {}

    def models(self) -> list[dict]:
        return [{"name": choice.name, "label": choice.provider.label, "model": choice.model}
                for choice in self._catalog.choices]

    def review(self, request: ReviewRequest) -> AlertReview:
        return self._run(request.model, lambda assistant: assistant.review(request.alerts))

    def answer(self, request: AnswerRequest) -> ShortAnswer:
        return self._run(request.model,
                         lambda assistant: assistant.answer(request.alert, request.question, request.history))

    def _run(self, name: str, task: Callable):
        choice = self._catalog.find(name)
        if choice is None:
            raise HTTPException(404, "This AI model is not set up.")
        try:
            if name not in self._assistants:
                self._assistants[name] = AlertAssistant(choice.create(), self._redactor)
            return task(self._assistants[name])
        except RateLimitError as error:
            raise HTTPException(429, "This AI model has reached its limit.") from error
        except (LlmError, AssistantError) as error:
            # Only the kind of error is logged, because its message can repeat log text.
            logger.warning("%s failed: %s", name, type(error.__cause__ or error).__name__)
            raise HTTPException(502, "This AI model gave no usable answer.") from error
