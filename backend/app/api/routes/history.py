from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_
from app.db.database import get_db
from app.db.models import User, Question, Submission, Analysis
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/history", tags=["History"])


@router.get("/questions")
async def get_question_history(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=50),
    search: str = Query("", max_length=200),
    response_type: str = Query(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    uid = current_user.id
    query = db.query(Question).filter(Question.user_id == uid)

    if search:
        query = query.filter(Question.question.ilike(f"%{search}%"))
    if response_type:
        query = query.filter(Question.response_type == response_type)

    total = query.count()
    items = (
        query.order_by(desc(Question.created_at))
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return {
        "items": [
            {
                "id": q.id,
                "question": q.question,
                "response_type": q.response_type.value if q.response_type else "",
                "ai_response": q.ai_response,
                "created_at": q.created_at,
            }
            for q in items
        ],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page,
    }


@router.get("/analyses")
async def get_analysis_history(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=50),
    search: str = Query("", max_length=200),
    language: str = Query(""),
    min_score: float = Query(0, ge=0, le=100),
    max_score: float = Query(100, ge=0, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    uid = current_user.id
    query = (
        db.query(Analysis, Submission)
        .join(Submission)
        .filter(Submission.user_id == uid)
        .filter(Analysis.total_score >= min_score)
        .filter(Analysis.total_score <= max_score)
    )

    if language:
        query = query.filter(Submission.language.ilike(f"%{language}%"))
    if search:
        query = query.filter(
            or_(
                Submission.code.ilike(f"%{search}%"),
                Submission.problem_statement.ilike(f"%{search}%"),
            )
        )

    total = query.count()
    rows = (
        query.order_by(desc(Analysis.created_at))
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return {
        "items": [
            {
                "id": a.id,
                "submission_id": a.submission_id,
                "language": s.language,
                "code_preview": s.code[:120] + ("..." if len(s.code) > 120 else ""),
                "total_score": a.total_score,
                "weak_concept": a.weak_concept,
                "correctness": a.correctness,
                "readability": a.readability,
                "maintainability": a.maintainability,
                "efficiency": a.efficiency,
                "created_at": a.created_at,
            }
            for a, s in rows
        ],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page,
    }
