from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import PredictionLog
from app.db.session import get_db
from app.prediction.engine import predict
from app.prediction.schemas import PredictionRequest, PredictionResult

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.post("", response_model=PredictionResult)
def create_prediction(request: PredictionRequest, db: Session = Depends(get_db)) -> PredictionResult:
    try:
        result = predict(db, request.player_id, request.stat_key, request.line)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    db.add(
        PredictionLog(
            player_id=result.player_id,
            stat_key=result.stat_key,
            line=result.line,
            prob_over=result.prob_over,
            confidence_label=result.confidence_label,
            model_version=result.model_version,
        )
    )
    db.commit()
    return result
