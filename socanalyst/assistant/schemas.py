from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

SeverityName = Literal["low", "medium", "high", "critical"]
ShortText = Annotated[str, StringConstraints(max_length=300)]
LongText = Annotated[str, StringConstraints(max_length=2000)]


class EvidenceLine(BaseModel):
    line: int
    text: ShortText


class AlertInput(BaseModel):
    """One alert as the website shows it."""

    id: ShortText
    rule_id: ShortText
    title: ShortText
    severity: SeverityName
    technique: ShortText
    src_ip: ShortText | None = None
    users: list[ShortText] = Field(default=[], max_length=1000)
    lines: LongText
    reason: LongText
    evidence: list[EvidenceLine] = Field(max_length=10)


class Finding(BaseModel):
    alert_id: str = Field(description="The id of the alert, such as A1")
    verdict: Literal["true_positive", "false_positive", "needs_review"]
    severity: SeverityName
    reason: str = Field(description="One short sentence: why you chose this verdict and severity")
    steps: list[str] = Field(description="Two to four short steps that fix this problem, most urgent first")


class AlertReview(BaseModel):
    summary: str = Field(description="One or two short sentences about the whole log")
    findings: list[Finding] = Field(description="Exactly one finding for each alert")


class Turn(BaseModel):
    question: LongText
    answer: LongText


class ShortAnswer(BaseModel):
    answer: str = Field(description="The direct answer in one or two short sentences")
    steps: list[str] = Field(description="Up to five short steps in order, or an empty list if none are needed")
