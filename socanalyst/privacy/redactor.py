import re
from collections.abc import Iterable


class Redactor:
    """Replaces secrets in text with a fixed marker before the text is stored or sent anywhere."""

    MARKER = "****REDACTED****"

    _KEY_PATTERNS = (
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----",
        r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}",
        r"\bAIza[0-9A-Za-z_-]{35}\b",
        r"\bgh[pousr]_[A-Za-z0-9]{36,}\b",
        r"\bgithub_pat_[A-Za-z0-9_]{22,}\b",
        r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    )

    # Backslash is excluded from the value so an escaped "\n" in JSON text ends the match.
    _ASSIGNMENT = re.compile(
        r"(?i)(\b[A-Za-z0-9_]*(?:password|passwd|pwd|secret|token|api_?key|access_?key)[A-Za-z0-9_]*"
        r"[\"']?\s*[:=]\s*[\"']?)([^\s\"',;\\]+)"
    )

    def __init__(self, extra_patterns: Iterable[str] = ()) -> None:
        patterns = (*self._KEY_PATTERNS, *extra_patterns)
        self._keys = [re.compile(pattern) for pattern in patterns]

    def redact(self, text: str) -> str:
        for pattern in self._keys:
            text = pattern.sub(self.MARKER, text)
        return self._ASSIGNMENT.sub(self._mask_value, text)

    def _mask_value(self, match: re.Match) -> str:
        return match.group(1) + self.MARKER
