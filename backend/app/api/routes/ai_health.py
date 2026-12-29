from typing import Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.api.dependencies import get_current_user, require_role
from app.db.models import User
from app.services import ai_service

router = APIRouter(prefix="/ai", tags=["AI Orchestration"])


class DiagnoseRequest(BaseModel):
    provider: Optional[str] = None


@router.get("/health")
async def ai_provider_health(current_user: User = Depends(get_current_user)):
    return ai_service.get_provider_health()


@router.post("/diagnose")
async def diagnose_ai_provider(
    payload: DiagnoseRequest = DiagnoseRequest(),
    admin_user: User = Depends(require_role("institution_admin")),
):
    """Admin-only safe, low-cost live test request against an AI provider."""
    return await ai_service.diagnose_provider(payload.provider)
