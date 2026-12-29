from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field

from socanalyst.knowledge import Passage
from socanalyst.models import Incident


class TechniqueNote(BaseModel):
    technique: str = Field(description="An ATT&CK technique id from the incident, such as T1110")
    explanation: str = Field(description="What the attacker did, in plain language, citing log line numbers")
    reference: str = Field(description="One name from the allowed references, such as 'Playbook PB-01', or 'none'")


class ResponseAction(BaseModel):
    action: str = Field(description="One concrete step for the analyst, such as blocking an IP")
    priority: Literal["immediate", "soon", "later"]
    reference: str = Field(description="One name from the allowed references, such as 'Playbook PB-01', or 'none'")


class IncidentAssessment(BaseModel):
    verdict: Literal["true_positive", "false_positive", "needs_review"]
    severity: Literal["low", "medium", "high", "critical"]
    summary: str = Field(description="Two to four plain sentences a non-expert understands")
    techniques: list[TechniqueNote]
    actions: list[ResponseAction]
    confidence: float = Field(ge=0.0, le=1.0)


@dataclass(frozen=True)
class IncidentReport:
    """Everything the dashboard shows for one analysed incident."""

    incident: Incident
    assessment: IncidentAssessment
    passages: list[Passage]
    links: tuple[tuple[str, str], ...] = ()  # (alert title, reference it retrieved)
