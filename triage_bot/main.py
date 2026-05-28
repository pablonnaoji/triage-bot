#!/usr/bin/env python3
"""
Usage:
  python -m triage_bot.main --source chat --message "I can't log in"
  echo "My invoice is wrong" | python -m triage_bot.main --source email
  python -m triage_bot.main --source web_form --sender "alice@example.com" \
      --subject "Billing issue" --message "I was charged twice this month"
"""

import argparse
import sys

from .models import Ticket, TicketSource
from .pipeline import run_pipeline


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Triage Bot — classify and route a support ticket")
    parser.add_argument(
        "--source",
        choices=[s.value for s in TicketSource],
        required=True,
        help="Channel the ticket arrived through",
    )
    parser.add_argument("--message", help="Ticket body (reads stdin if omitted)")
    parser.add_argument("--sender", help="Sender address or identifier")
    parser.add_argument("--subject", help="Subject line (email / web form)")
    return parser.parse_args()


def main() -> None:
    args = _parse_args()

    body = args.message if args.message else sys.stdin.read().strip()
    if not body:
        print("Error: ticket body is empty.", file=sys.stderr)
        sys.exit(1)

    ticket = Ticket(
        source=TicketSource(args.source),
        body=body,
        sender=args.sender,
        subject=args.subject,
    )

    result = run_pipeline(ticket)

    print(f"\n{'='*60}")
    print(f"Ticket ID : {result.ticket.id}")
    print(f"Priority  : {result.classification.priority.value}")
    print(f"Category  : {result.classification.category.value}")
    print(f"Confidence: {result.classification.confidence:.0%}")
    print(f"Outcome   : {result.outcome.value}")
    print(f"{'='*60}\n")
    print(result.response)


if __name__ == "__main__":
    main()
