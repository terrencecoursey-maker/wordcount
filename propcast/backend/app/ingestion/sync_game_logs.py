import logging
from datetime import date, datetime

from sqlalchemy.orm import Session

from app.db.models import Game, Player, PlayerGameStat
from app.ingestion.balldontlie_client import BallDontLieClient
from app.leagues import get_adapter

logger = logging.getLogger(__name__)


def _parse_date(raw_date: str) -> date:
    return datetime.fromisoformat(raw_date.replace("Z", "+00:00")).date()


def _get_or_create_game(db: Session, league: str, raw_game: dict) -> Game:
    game = (
        db.query(Game)
        .filter(Game.league == league, Game.external_id == str(raw_game["id"]))
        .one_or_none()
    )
    if game is None:
        game = Game(league=league, external_id=str(raw_game["id"]))
        db.add(game)
        db.flush()

    game.game_date = _parse_date(raw_game["date"])
    game.season = raw_game.get("season")
    game.status = raw_game.get("status", "final")
    return game


def sync_game_logs_for_player(db: Session, league: str, player: Player, season: int) -> int:
    """Backfills/refreshes a single player's per-game stat lines for a season.

    Uses the league adapter to translate the raw BALLDONTLIE stat payload
    into this league's stat_key -> value dict, keeping league-specific field
    names out of the shared ingestion/prediction code.
    """
    adapter = get_adapter(league)
    count = 0
    with BallDontLieClient(league=league) as client:
        for raw_stat in client.get_season_game_logs(player.external_id, season):
            raw_game = raw_stat.get("game")
            if not raw_game:
                continue
            game = _get_or_create_game(db, league, raw_game)

            row = (
                db.query(PlayerGameStat)
                .filter(PlayerGameStat.player_id == player.id, PlayerGameStat.game_id == game.id)
                .one_or_none()
            )
            if row is None:
                row = PlayerGameStat(player_id=player.id, game_id=game.id)
                db.add(row)

            row.game_date = game.game_date
            row.minutes_played = adapter.extract_minutes(raw_stat)
            row.stats = adapter.extract_stats(raw_stat)
            count += 1

    db.commit()
    return count


def sync_game_logs_for_league(db: Session, league: str, season: int) -> int:
    """Backfills every active player in the league for the given season.

    Runs sequentially and commits per player so it is safe to interrupt and
    re-run -- already-synced players are simply upserted again, not duplicated.
    """
    total = 0
    players = db.query(Player).filter(Player.league == league, Player.active.is_(True)).all()
    for i, player in enumerate(players):
        try:
            total += sync_game_logs_for_player(db, league, player, season)
        except Exception:
            logger.exception("Failed syncing game logs for player %s (%s)", player.id, player.full_name)
            db.rollback()
        if (i + 1) % 25 == 0:
            logger.info("Backfilled game logs for %d/%d %s players", i + 1, len(players), league)
    return total
