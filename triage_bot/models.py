from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class TicketSource(str, Enum):
    chat = "chat"
    email = "email"
    web_form = "web_form"


class TicketPriority(str, Enum):
    P1 = "P1"  # Critical / incident
    P2 = "P2"  # High
    P3 = "P3"  # Medium
    P4 = "P4"  # Low


class TicketCategory(str, Enum):
    billing = "billing"
    technical = "technical"
    account = "account"
    security = "security"
    general = "general"


class Ticket(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source: TicketSource
    body: str
    sender: Optional[str] = None
    subject: Optional[str] = None
    received_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Classification(BaseModel):
    category: TicketCategory
    priority: TicketPriority
    confidence: float = Field(ge=0.0, le=1.0)
    summary: str
    auto_resolvable: bool
    resolution_suggestion: Optional[str] = None
    reasoning: str


class TeamAssignment(BaseModel):
    team_key: str
    team_name: str
    team_email: str
    escalation_email: str
    sla_minutes: int


class TriageOutcome(str, Enum):
    auto_resolved = "auto_resolved"
    routed_to_human = "routed_to_human"


class TriageResult(BaseModel):
    ticket: Ticket
    classification: Classification
    assignment: TeamAssignment
    outcome: TriageOutcome
    response: str
    triaged_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
