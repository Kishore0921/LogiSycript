from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.api.dependencies import get_current_user
from app.db.models import User
from app.services import execution_service

router = APIRouter(prefix="/execute", tags=["Code Execution"])


class ExecuteRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=50000)
    language: str = Field(..., min_length=1, max_length=50)
    stdin: str = Field("", max_length=5000)


@router.get("/languages")
async def supported_languages():
    return {
        "configured": execution_service.is_execution_configured(),
        "languages": execution_service.get_supported_languages(),
    }


@router.post("")
async def run_code(
    payload: ExecuteRequest,
    current_user: User = Depends(get_current_user),
):
    return await execution_service.execute_code(
        code=payload.code,
        language=payload.language,
        stdin=payload.stdin,
    )
