from fastapi import APIRouter

from app.api.schemas import LeagueOut

router = APIRouter(prefix="/leagues", tags=["leagues"])

_LEAGUES = [
    LeagueOut(code="nba", name="NBA", status="active"),
    LeagueOut(code="nfl", name="NFL", status="coming_soon"),
    LeagueOut(code="nhl", name="NHL", status="coming_soon"),
    LeagueOut(code="mlb", name="MLB", status="coming_soon"),
]


@router.get("", response_model=list[LeagueOut])
def list_leagues() -> list[LeagueOut]:
    return _LEAGUES
