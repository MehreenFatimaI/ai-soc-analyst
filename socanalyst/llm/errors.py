class LlmError(Exception):
    """The language model could not produce an answer."""


class RateLimitError(LlmError):
    """The model provider refused the request because of rate limits (HTTP 429)."""
