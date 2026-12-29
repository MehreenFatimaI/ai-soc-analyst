import pytest

from socanalyst.llm import PROVIDERS, ModelCatalog
from socanalyst.llm.claude_client import ClaudeClient
from socanalyst.llm.openai_client import GROQ_BASE_URL, OpenAiCompatibleClient


def test_only_providers_with_a_key_are_offered():
    catalog = ModelCatalog.from_environment({"GEMINI_API_KEY": " ", "GROQ_API_KEY": "g", "OPENAI_API_KEY": "o"})

    assert [choice.name for choice in catalog.choices] == ["groq", "openai"]
    assert catalog.default().name == "groq"


def test_preferred_provider_and_model_override():
    catalog = ModelCatalog.from_environment({"GROQ_API_KEY": "g", "ANTHROPIC_API_KEY": "a", "LLM_PROVIDER": "Claude",
                                             "CLAUDE_MODEL": "claude-sonnet-5-6"})

    assert catalog.default().label == "Anthropic Claude (claude-sonnet-5-6)"


def test_unknown_preference_falls_back_to_the_first_provider():
    catalog = ModelCatalog.from_environment({"OPENAI_API_KEY": "o", "LLM_PROVIDER": "claude"})

    assert catalog.default().name == "openai"


def test_no_keys_means_ai_is_off():
    catalog = ModelCatalog.from_environment({})

    assert (catalog.enabled, catalog.default()) == (False, None)


@pytest.mark.parametrize(("name", "expected"), [("claude", ClaudeClient), ("openai", OpenAiCompatibleClient),
                                                ("groq", OpenAiCompatibleClient), ("nvidia", OpenAiCompatibleClient),
                                                ("mistral", OpenAiCompatibleClient),
                                                ("openrouter", OpenAiCompatibleClient)])
def test_choice_creates_the_right_client(name, expected):
    keys = {provider.name: provider.key_variable for provider in PROVIDERS}
    client = ModelCatalog.from_environment({keys[name]: "test-key"}).find(name).create()

    assert isinstance(client, expected)


@pytest.mark.parametrize(("name", "host"), [("nvidia", "integrate.api.nvidia.com"), ("mistral", "api.mistral.ai"),
                                            ("openrouter", "openrouter.ai")])
def test_keys_only_go_to_their_own_provider(name, host):
    client = ModelCatalog.from_environment({f"{name.upper()}_API_KEY": "test-key"}).find(name).create()

    assert client._client.base_url.host == host


def test_groq_uses_its_openai_compatible_endpoint():
    client = ModelCatalog.from_environment({"GROQ_API_KEY": "test-key"}).find("groq").create()

    assert str(client._client.base_url).rstrip("/") == GROQ_BASE_URL
