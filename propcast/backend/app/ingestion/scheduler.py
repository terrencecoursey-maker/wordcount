import logging
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler

from app.db.session import SessionLocal
from app.ingestion.sync_game_logs import sync_game_logs_for_league
from app.ingestion.sync_players import sync_players
from app.ingestion.sync_teams import sync_teams

logger = logging.getLogger(__name__)

SUPPORTED_LEAGUES = ["nba"]


def current_season() -> int:
    """NBA seasons are labeled by their starting year (e.g. the 2025-26
    season is season=2025). Games from Oct-Dec belong to the season
    starting that year; Jan-Sep belong to the season that started the
    previous year."""
    now = datetime.utcnow()
    return now.year if now.month >= 10 else now.year - 1


def run_nightly_refresh() -> None:
    db = SessionLocal()
    try:
        for league in SUPPORTED_LEAGUES:
            sync_teams(db, league)
            sync_players(db, league)
            sync_game_logs_for_league(db, league, current_season())
    finally:
        db.close()


def start_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="UTC")
    scheduler.add_job(run_nightly_refresh, "cron", hour=9, minute=0, id="nightly_refresh")
    scheduler.start()
    logger.info("Ingestion scheduler started (nightly refresh at 09:00 UTC)")
    return scheduler
