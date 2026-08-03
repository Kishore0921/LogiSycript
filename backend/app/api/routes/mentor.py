import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User, Question, ResponseTypeEnum
from app.schemas.schemas import MentorRequest, QuestionOut
from app.services import ai_service
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/mentor", tags=["Code Mentor"])


@router.post("/codeit")
async def code_it(
    payload: MentorRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate a structured 'Code It' response for a programming question."""
    result = await ai_service.get_codeit_response(payload.question)

    # Persist to DB
    question_record = Question(
        user_id=current_user.id,
        question=payload.question,
        response_type=ResponseTypeEnum.codeit,
        ai_response=json.dumps(result),
    )
    db.add(question_record)
    db.commit()
    db.refresh(question_record)

    return {
        "id": question_record.id,
        "response_type": "Code It",
        "data": result,
        "created_at": question_record.created_at,
    }


@router.post("/learn")
async def learn(
    payload: MentorRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate a beginner-friendly 'Learn' response for a programming concept."""
    result = await ai_service.get_learn_response(payload.question)

    question_record = Question(
        user_id=current_user.id,
        question=payload.question,
        response_type=ResponseTypeEnum.learn,
        ai_response=json.dumps(result),
    )
    db.add(question_record)
    db.commit()
    db.refresh(question_record)

    return {
        "id": question_record.id,
        "response_type": "Learn",
        "data": result,
        "created_at": question_record.created_at,
    }
