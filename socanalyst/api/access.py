import secrets

from fastapi import HTTPException, Request


class ApiKeyGuard:
    """Lets only callers that send the shared key reach the API. Without a key, everyone may call it."""

    def __init__(self, key: str | None) -> None:
        self._expected = f"Bearer {key}".encode() if key else None

    def __call__(self, request: Request) -> None:
        sent = request.headers.get("authorization", "").encode()
        if self._expected and not secrets.compare_digest(sent, self._expected):
            raise HTTPException(401, "This API needs a valid key.")
