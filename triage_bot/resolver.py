from .config import AUTO_RESOLVE_CONFIDENCE_THRESHOLD
from .models import (
    Classification,
    TeamAssignment,
    TicketPriority,
    TriageOutcome,
)

_HANDOFF_TEMPLATE = """\
[TRIAGE BOT — HUMAN HANDOFF]

Ticket summary : {summary}
Priority       : {priority}
Category       : {category}
Assigned to    : {team_name} <{team_email}>
SLA            : Respond within {sla_minutes} minutes
Escalation     : {escalation_email}

--- Bot reasoning ---
{reasoning}
--------------------

Please review and respond to the customer."""

_AUTO_RESOLVE_TEMPLATE = """\
[TRIAGE BOT — AUTO-RESOLVED]

{resolution}

---
This ticket was resolved automatically with {confidence:.0%} confidence.
If you need further assistance, reply to this message and a human agent will follow up."""


def decide(
    classification: Classification, assignment: TeamAssignment
) -> tuple[TriageOutcome, str]:
    can_auto_resolve = (
        classification.auto_resolvable
        and classification.confidence <= AUTO_RESOLVE_CONFIDENCE_THRESHOLD
        and classification.priority != TicketPriority.P1
        and classification.resolution_suggestion is not None
    )

    if can_auto_resolve:
        response = _AUTO_RESOLVE_TEMPLATE.format(
            resolution=classification.resolution_suggestion,
            confidence=classification.confidence,
        )
        return TriageOutcome.auto_resolved, response

    response = _HANDOFF_TEMPLATE.format(
        summary=classification.summary,
        priority=classification.priority.value,
        category=classification.category.value,
        team_name=assignment.team_name,
        team_email=assignment.team_email,
        sla_minutes=assignment.sla_minutes,
        escalation_email=assignment.escalation_email,
        reasoning=classification.reasoning,
    )
    return TriageOutcome.routed_to_human, response
