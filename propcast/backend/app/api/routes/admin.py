import logging

from fastapi import APIRouter, BackgroundTasks, Header, HTTPException

from app.core.config import get_settings
from app.ingestion.scheduler import run_nightly_refresh

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/refresh")
def trigger_refresh(background_tasks: BackgroundTasks, x_admin_token: str = Header(default="")) -> dict:
    settings = get_settings()
    if not settings.admin_token or x_admin_token != settings.admin_token:
        raise HTTPException(status_code=403, detail="Invalid or missing admin token")

    background_tasks.add_task(run_nightly_refresh)
    return {"status": "refresh_started"}
