import json
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.db.database import get_db
from app.db.models import Question, ResponseTypeEnum, User
from app.schemas.schemas import MentorRequest
from app.services import ai_service
from app.services.audit_service import log_action
from app.services.gamification_service import award_xp

router = APIRouter(prefix="/mentor", tags=["Code Mentor"])


@router.post("/codeit")
async def code_it(
    payload: MentorRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate a structured 'Code It' response for a programming question."""
    result = await ai_service.get_codeit_response(
        question=payload.question,
        language=payload.language or "General",
        context=payload.context,
    )
    if result.get("error"):
        log_action(
            db,
            action="mentor_codeit",
            user_id=current_user.id,
            result="failure",
            details={"error": result.get("message")},
            ip_address=request.client.host if request.client else None,
        )
        raise HTTPException(status_code=503, detail=result.get("message"))

    provider_used = result.pop("_provider_used", None)
    latency_ms = result.pop("_latency_ms", None)

    question_record = Question(
        user_id=current_user.id,
        question=payload.question,
        language=payload.language or result.get("language") or "General",
        response_type=ResponseTypeEnum.codeit,
        ai_response=json.dumps(result),
    )
    db.add(question_record)
    db.commit()
    db.refresh(question_record)

    award_xp(db, current_user, "mentor_question", 5, unique_key=f"q_{question_record.id}")
    log_action(
        db,
        action="mentor_codeit",
        user_id=current_user.id,
        resource_type="question",
        resource_id=question_record.id,
        details={"provider": provider_used, "latency_ms": latency_ms},
        ip_address=request.client.host if request.client else None,
    )

    return {
        "id": question_record.id,
        "response_type": "Code It",
        "language": question_record.language,
        "data": result,
        "created_at": question_record.created_at,
    }


@router.post("/learn")
async def learn(
    payload: MentorRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate a beginner-friendly 'Learn' response for a programming concept."""
    result = await ai_service.get_learn_response(
        question=payload.question,
        language=payload.language or "General",
        context=payload.context,
    )
    if result.get("error"):
        log_action(
            db,
            action="mentor_learn",
            user_id=current_user.id,
            result="failure",
            details={"error": result.get("message")},
            ip_address=request.client.host if request.client else None,
        )
        raise HTTPException(status_code=503, detail=result.get("message"))

    provider_used = result.pop("_provider_used", None)
    latency_ms = result.pop("_latency_ms", None)

    question_record = Question(
        user_id=current_user.id,
        question=payload.question,
        language=payload.language or "General",
        response_type=ResponseTypeEnum.learn,
        ai_response=json.dumps(result),
    )
    db.add(question_record)
    db.commit()
    db.refresh(question_record)

    award_xp(db, current_user, "mentor_learn", 5, unique_key=f"q_{question_record.id}")
    log_action(
        db,
        action="mentor_learn",
        user_id=current_user.id,
        resource_type="question",
        resource_id=question_record.id,
        details={"provider": provider_used, "latency_ms": latency_ms},
        ip_address=request.client.host if request.client else None,
    )

    return {
        "id": question_record.id,
        "response_type": "Learn",
        "language": question_record.language,
        "data": result,
        "created_at": question_record.created_at,
    }
