from types import SimpleNamespace

import httpx2


def http_response(status: int) -> httpx2.Response:
    return httpx2.Response(status, request=httpx2.Request("POST", "https://api.test/v1"))


class Recorder:
    """Stands in for one SDK method: returns the queued replies in order and records each call."""

    def __init__(self, *replies) -> None:
        self.replies = list(replies)
        self.calls: list[dict] = []

    def __call__(self, **options):
        # Copy lists so later changes to the conversation do not rewrite what was sent.
        self.calls.append({key: list(value) if isinstance(value, list) else value for key, value in options.items()})
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def block(kind: str, **fields) -> SimpleNamespace:
    return SimpleNamespace(type=kind, **fields)
