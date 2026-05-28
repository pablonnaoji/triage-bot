from .audit import log
from .classifier import classify
from .models import Ticket, TriageResult
from .resolver import decide
from .router import route


def run_pipeline(ticket: Ticket) -> TriageResult:
    classification = classify(ticket)
    assignment = route(classification)
    outcome, response = decide(classification, assignment)

    result = TriageResult(
        ticket=ticket,
        classification=classification,
        assignment=assignment,
        outcome=outcome,
        response=response,
    )

    log(result)
    return result
