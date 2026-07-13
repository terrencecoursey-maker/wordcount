import logging

from sqlalchemy.orm import Session

from app.db.models import Team
from app.ingestion.balldontlie_client import BallDontLieClient

logger = logging.getLogger(__name__)


def sync_teams(db: Session, league: str) -> int:
    """Upserts every team for the league. Returns the number of teams synced."""
    count = 0
    with BallDontLieClient(league=league) as client:
        for raw in client.get_teams():
            _upsert_team(db, league, raw)
            count += 1
    db.commit()
    logger.info("Synced %d teams for %s", count, league)
    return count


def _upsert_team(db: Session, league: str, raw: dict) -> None:
    existing = (
        db.query(Team)
        .filter(Team.league == league, Team.external_id == str(raw["id"]))
        .one_or_none()
    )
    if existing is None:
        existing = Team(league=league, external_id=str(raw["id"]))
        db.add(existing)

    existing.name = raw.get("full_name") or raw.get("name") or ""
    existing.abbreviation = raw.get("abbreviation", "")
    existing.conference = raw.get("conference")
    existing.division = raw.get("division")
    existing.logo_url = raw.get("logo") or raw.get("logo_url")
