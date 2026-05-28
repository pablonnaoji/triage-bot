import json

import anthropic

from .config import ANTHROPIC_API_KEY, MODEL
from .models import Classification, TicketCategory, TicketPriority, Ticket

_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

_CLASSIFY_TOOL = {
    "name": "classify_ticket",
    "description": "Classify a support ticket and decide how to handle it.",
    "input_schema": {
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "enum": ["billing", "technical", "account", "security", "general"],
                "description": "Primary category of the ticket.",
            },
            "priority": {
                "type": "string",
                "enum": ["P1", "P2", "P3", "P4"],
                "description": (
                    "P1=Critical/incident (service down, data loss, security breach), "
                    "P2=High (major feature broken, significant degradation), "
                    "P3=Medium (minor bug, workaround exists), "
                    "P4=Low (question, enhancement request, cosmetic issue)."
                ),
            },
            "confidence": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0,
                "description": "Confidence in this classification (0–1).",
            },
            "summary": {
                "type": "string",
                "description": "One-sentence summary of the ticket for the receiving team.",
            },
            "auto_resolvable": {
                "type": "boolean",
                "description": (
                    "True only if the issue is a common, well-understood problem "
                    "with a standard self-service fix (e.g. password reset, invoice "
                    "download link, known workaround for a documented bug)."
                ),
            },
            "resolution_suggestion": {
                "type": "string",
                "description": (
                    "The exact reply to send the customer if auto_resolvable is true. "
                    "Omit if auto_resolvable is false."
                ),
            },
            "reasoning": {
                "type": "string",
                "description": (
                    "Internal reasoning: why this category/priority was chosen and "
                    "what signals in the message drove the decision. "
                    "Attached to the ticket when handing off to a human agent."
                ),
            },
        },
        "required": [
            "category",
            "priority",
            "confidence",
            "summary",
            "auto_resolvable",
            "reasoning",
        ],
    },
}

_SYSTEM_PROMPT = """You are a support-ticket triage engine. Your job is to analyse an
incoming support ticket and produce a precise, actionable classification.

Rules:
- Security issues (breach, unauthorized access, data leak) are always at least P2.
- When in doubt about severity, prefer the higher priority.
- auto_resolvable must be false for any P1 ticket.
- resolution_suggestion must be a complete, polite customer-facing message.
- reasoning is internal — be concise but specific about which signals matter."""


def classify(ticket: Ticket) -> Classification:
    context_lines = []
    if ticket.subject:
        context_lines.append(f"Subject: {ticket.subject}")
    if ticket.sender:
        context_lines.append(f"From: {ticket.sender}")
    context_lines.append(f"Source: {ticket.source.value}")
    context_lines.append(f"\n{ticket.body}")
    user_message = "\n".join(context_lines)

    response = _client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=_SYSTEM_PROMPT,
        tools=[_CLASSIFY_TOOL],
        tool_choice={"type": "tool", "name": "classify_ticket"},
        messages=[{"role": "user", "content": user_message}],
    )

    tool_use_block = next(b for b in response.content if b.type == "tool_use")
    data = tool_use_block.input

    return Classification(
        category=TicketCategory(data["category"]),
        priority=TicketPriority(data["priority"]),
        confidence=data["confidence"],
        summary=data["summary"],
        auto_resolvable=data["auto_resolvable"],
        resolution_suggestion=data.get("resolution_suggestion"),
        reasoning=data["reasoning"],
    )
