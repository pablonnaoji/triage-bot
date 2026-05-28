import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY: str = os.environ["ANTHROPIC_API_KEY"]
AUDIT_LOG_PATH: Path = Path(os.getenv("AUDIT_LOG_PATH", "audit.jsonl"))
AUTO_RESOLVE_CONFIDENCE_THRESHOLD: float = float(
    os.getenv("AUTO_RESOLVE_CONFIDENCE_THRESHOLD", "0.85")
)
MODEL: str = "claude-sonnet-4-6"
TEAMS_CONFIG_PATH: Path = Path(__file__).parent.parent / "data" / "teams.json"
