from dataclasses import dataclass


@dataclass(frozen=True)
class Passage:
    """One section of a security reference, such as a single OWASP or MITRE entry."""

    reference: str
    title: str
    source: str
    url: str
    text: str
