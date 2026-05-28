import json

from .config import TEAMS_CONFIG_PATH
from .models import Classification, TeamAssignment

_teams: dict = {}


def _load_teams() -> dict:
    global _teams
    if not _teams:
        with open(TEAMS_CONFIG_PATH) as f:
            _teams = json.load(f)["teams"]
    return _teams


def route(classification: Classification) -> TeamAssignment:
    teams = _load_teams()
    team_key = classification.category.value
    team = teams[team_key]
    sla = team["sla_minutes"][classification.priority.value]
    return TeamAssignment(
        team_key=team_key,
        team_name=team["name"],
        team_email=team["email"],
        escalation_email=team["escalation"],
        sla_minutes=sla,
    )
