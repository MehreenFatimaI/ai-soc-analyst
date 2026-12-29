import os
from collections.abc import Mapping
from dataclasses import dataclass

from socanalyst.llm.language_model import LanguageModel


@dataclass(frozen=True)
class Provider:
    name: str
    label: str
    key_variable: str
    model_variable: str
    default_model: str


# Order used when LLM_PROVIDER is not set: free tiers first.
PROVIDERS = (
    Provider("gemini", "Google Gemini", "GEMINI_API_KEY", "GEMINI_MODEL", "gemini-3.5-flash-lite"),
    Provider("groq", "Groq", "GROQ_API_KEY", "GROQ_MODEL", "openai/gpt-oss-120b"),
    Provider("nvidia", "NVIDIA", "NVIDIA_API_KEY", "NVIDIA_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b"),
    Provider("mistral", "Mistral", "MISTRAL_API_KEY", "MISTRAL_MODEL", "mistral-small-latest"),
    Provider("openrouter", "OpenRouter", "OPENROUTER_API_KEY", "OPENROUTER_MODEL", "nvidia/nemotron-3.5-super-vl:free"),
    Provider("openai", "OpenAI", "OPENAI_API_KEY", "OPENAI_MODEL", "gpt-6-luna"),
    Provider("claude", "Anthropic Claude", "ANTHROPIC_API_KEY", "CLAUDE_MODEL", "claude-opus-5-6"),
)

NO_KEY_MESSAGE = ("No AI provider key is set. Add a key such as GEMINI_API_KEY or GROQ_API_KEY to the .env file "
                  "(see SETUP.md).")


@dataclass(frozen=True)
class ModelChoice:
    """One provider whose API key is set, with the model to use."""

    provider: Provider
    api_key: str
    model: str

    @property
    def name(self) -> str:
        return self.provider.name

    @property
    def label(self) -> str:
        return f"{self.provider.label} ({self.model})"

    def create(self) -> LanguageModel:
        # Each SDK is imported only when its provider is used.
        if self.name == "gemini":
            from socanalyst.llm.gemini_client import GeminiClient

            return GeminiClient(self.api_key, self.model)
        if self.name == "claude":
            from socanalyst.llm.claude_client import ClaudeClient

            return ClaudeClient(self.api_key, self.model)
        from socanalyst.llm.openai_client import ENDPOINTS, OpenAiCompatibleClient

        base_url, json_options = ENDPOINTS.get(self.name, (None, None))
        return OpenAiCompatibleClient(self.api_key, self.model, self.provider.label, base_url,
                                      json_options=json_options)


@dataclass(frozen=True)
class ModelCatalog:
    """The AI providers that can be used: every provider with an API key, the preferred one first."""

    choices: tuple[ModelChoice, ...]
    preferred: str = ""

    @classmethod
    def from_environment(cls, environment: Mapping[str, str] = os.environ) -> "ModelCatalog":
        choices = tuple(
            ModelChoice(p, environment[p.key_variable].strip(),
                        environment.get(p.model_variable, "").strip() or p.default_model)
            for p in PROVIDERS if environment.get(p.key_variable, "").strip()
        )
        return cls(choices, environment.get("LLM_PROVIDER", "").strip().lower())

    @property
    def enabled(self) -> bool:
        return bool(self.choices)

    def default(self) -> ModelChoice | None:
        return self.find(self.preferred) or (self.choices[0] if self.choices else None)

    def find(self, name: str) -> ModelChoice | None:
        return next((choice for choice in self.choices if choice.name == name), None)
