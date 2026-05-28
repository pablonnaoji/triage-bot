import json

from .config import AUDIT_LOG_PATH
from .models import TriageResult


def log(result: TriageResult) -> None:
    entry = {
        "ticket_id": result.ticket.id,
        "received_at": result.ticket.received_at.isoformat(),
        "triaged_at": result.triaged_at.isoformat(),
        "source": result.ticket.source.value,
        "sender": result.ticket.sender,
        "subject": result.ticket.subject,
        "category": result.classification.category.value,
        "priority": result.classification.priority.value,
        "confidence": result.classification.confidence,
        "auto_resolvable": result.classification.auto_resolvable,
        "outcome": result.outcome.value,
        "assigned_team": result.assignment.team_key,
        "sla_minutes": result.assignment.sla_minutes,
        "summary": result.classification.summary,
        "reasoning": result.classification.reasoning,
    }
    with open(AUDIT_LOG_PATH, "a") as f:
        f.write(json.dumps(entry) + "\n")
