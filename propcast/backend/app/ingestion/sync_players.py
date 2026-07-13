import logging

from sqlalchemy.orm import Session

from app.db.models import Player, Team
from app.ingestion.balldontlie_client import BallDontLieClient

logger = logging.getLogger(__name__)


def sync_players(db: Session, league: str) -> int:
    """Upserts every active player for the league. Returns players synced."""
    count = 0
    with BallDontLieClient(league=league) as client:
        for raw in client.get_active_players():
            _upsert_player(db, league, raw)
            count += 1
    db.commit()
    logger.info("Synced %d active players for %s", count, league)
    return count


def _upsert_player(db: Session, league: str, raw: dict) -> None:
    existing = (
        db.query(Player)
        .filter(Player.league == league, Player.external_id == str(raw["id"]))
        .one_or_none()
    )
    if existing is None:
        existing = Player(league=league, external_id=str(raw["id"]))
        db.add(existing)

    existing.first_name = raw.get("first_name", "")
    existing.last_name = raw.get("last_name", "")
    existing.position = raw.get("position")
    existing.headshot_url = raw.get("headshot_url") or raw.get("photo_url")
    existing.active = True

    team_raw = raw.get("team")
    if team_raw and team_raw.get("id") is not None:
        team = (
            db.query(Team)
            .filter(Team.league == league, Team.external_id == str(team_raw["id"]))
            .one_or_none()
        )
        if team is not None:
            existing.team_id = team.id
