from fastapi import APIRouter, Depends
from app.api.dependencies import get_current_user
from app.db.models import User
from app.services import ai_service

router = APIRouter(prefix="/ai", tags=["AI Orchestration"])


@router.get("/health")
async def ai_provider_health(current_user: User = Depends(get_current_user)):
    return ai_service.get_provider_health()
