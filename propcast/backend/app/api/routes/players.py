from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.schemas import GameLogEntryOut, PlayerDetailOut, SeasonAverageOut, StatCategoryOut
from app.db.models import Player, PlayerGameStat, PlayerSeasonAverage
from app.db.session import get_db
from app.leagues import get_adapter
from app.ingestion.scheduler import current_season

router = APIRouter(tags=["players"])


@router.get("/stat-categories", response_model=list[StatCategoryOut])
def stat_categories(league: str = Query("nba")) -> list[StatCategoryOut]:
    adapter = get_adapter(league)
    return [
        StatCategoryOut(stat_key=sd.key, display_name=sd.display_name, category=sd.category)
        for sd in adapter.stat_defs
    ]


@router.get("/players", response_model=list[PlayerDetailOut])
def search_players(
    league: str = Query("nba"),
    search: str = Query("", alias="search"),
    limit: int = Query(25, le=100),
    db: Session = Depends(get_db),
) -> list[Player]:
    query = db.query(Player).filter(Player.league == league, Player.active.is_(True))
    if search:
        like = f"%{search.lower()}%"
        query = query.filter(
            (Player.first_name + " " + Player.last_name).ilike(like)
        )
    return query.order_by(Player.last_name).limit(limit).all()


@router.get("/players/{player_id}", response_model=PlayerDetailOut)
def get_player(player_id: int, db: Session = Depends(get_db)) -> PlayerDetailOut:
    player = db.get(Player, player_id)
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")

    averages = (
        db.query(PlayerSeasonAverage)
        .filter(
            PlayerSeasonAverage.player_id == player_id,
            PlayerSeasonAverage.season == current_season(),
        )
        .all()
    )
    detail = PlayerDetailOut.model_validate(player)
    detail.season_averages = [
        SeasonAverageOut(
            stat_key=a.stat_key,
            avg_value=a.avg_value,
            std_dev=a.std_dev,
            games_played=a.games_played,
        )
        for a in averages
    ]
    return detail


@router.get("/players/{player_id}/game-log", response_model=list[GameLogEntryOut])
def player_game_log(
    player_id: int,
    limit: int = Query(10, le=82),
    db: Session = Depends(get_db),
) -> list[PlayerGameStat]:
    player = db.get(Player, player_id)
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")

    rows = (
        db.query(PlayerGameStat)
        .filter(PlayerGameStat.player_id == player_id, PlayerGameStat.minutes_played > 0)
        .order_by(PlayerGameStat.game_date.desc())
        .limit(limit)
        .all()
    )
    return rows
