from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.schemas import TeamOut
from app.db.models import Team
from app.db.session import get_db

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("", response_model=list[TeamOut])
def list_teams(league: str = Query("nba"), db: Session = Depends(get_db)) -> list[Team]:
    return db.query(Team).filter(Team.league == league).order_by(Team.name).all()
