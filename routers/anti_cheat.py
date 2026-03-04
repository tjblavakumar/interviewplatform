"""
Anti-cheat router for the Technical Interview Platform
Handles anti-cheat event logging from frontend monitoring scripts
"""

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from services.anti_cheat import AntiCheatService

router = APIRouter()


class AntiCheatEventRequest(BaseModel):
    session_id: str
    event_type: str
    timestamp: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


@router.post("/log")
async def log_anti_cheat_event(
    payload: AntiCheatEventRequest,
    db: Session = Depends(get_db)
):
    """Log an anti-cheat event for a session"""
    anti_cheat_service = AntiCheatService(db)
    return anti_cheat_service.log_event(
        session_id=payload.session_id,
        event_type=payload.event_type,
        details=payload.details
    )
