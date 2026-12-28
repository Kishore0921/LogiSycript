import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.db.database import get_db
from app.db.models import Analysis, Question, Submission, User

router = APIRouter(prefix="/history", tags=["History"])


@router.get("/questions")
async def get_question_history(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=50),
    search: str = Query("", max_length=200),
    response_type: str = Query(""),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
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
    order_fn = asc if sort_order == "asc" else desc
    items = (
        query.order_by(order_fn(Question.created_at))
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return {
        "items": [
            {
                "id": q.id,
                "question": q.question,
                "language": q.language or "General",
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


@router.get("/questions/{question_id}")
async def get_question_detail(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = (
        db.query(Question)
        .filter(Question.id == question_id, Question.user_id == current_user.id)
        .first()
    )
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return {
        "id": q.id,
        "question": q.question,
        "language": q.language or "General",
        "response_type": q.response_type.value if q.response_type else "",
        "ai_response": json.loads(q.ai_response) if q.ai_response else None,
        "created_at": q.created_at,
    }


@router.delete("/questions/{question_id}")
async def delete_question_history(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = (
        db.query(Question)
        .filter(Question.id == question_id, Question.user_id == current_user.id)
        .first()
    )
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    db.delete(q)
    db.commit()
    return {"message": "Question deleted"}


@router.get("/analyses")
async def get_analysis_history(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=50),
    search: str = Query("", max_length=200),
    language: str = Query(""),
    min_score: float = Query(0, ge=0, le=100),
    max_score: float = Query(100, ge=0, le=100),
    sort_by: str = Query("created_at", pattern="^(created_at|total_score)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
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
    sort_col = Analysis.total_score if sort_by == "total_score" else Analysis.created_at
    order_fn = asc if sort_order == "asc" else desc
    rows = (
        query.order_by(order_fn(sort_col))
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


@router.get("/analyses/{analysis_id}")
async def get_analysis_detail(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    row = (
        db.query(Analysis, Submission)
        .join(Submission)
        .filter(Analysis.id == analysis_id, Submission.user_id == current_user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Analysis not found")
    a, s = row
    return {
        "id": a.id,
        "submission_id": a.submission_id,
        "language": s.language,
        "problem_statement": s.problem_statement,
        "code": s.code,
        "correctness": a.correctness,
        "readability": a.readability,
        "maintainability": a.maintainability,
        "efficiency": a.efficiency,
        "total_score": a.total_score,
        "weak_concept": a.weak_concept,
        "error_analysis": json.loads(a.error_analysis) if a.error_analysis else {},
        "debugged_code": a.debugged_code,
        "optimization_suggestions": json.loads(a.optimization_suggestions) if a.optimization_suggestions else [],
        "time_complexity": a.time_complexity,
        "space_complexity": a.space_complexity,
        "created_at": a.created_at,
    }


@router.delete("/analyses/{analysis_id}")
async def delete_analysis_history(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    row = (
        db.query(Analysis, Submission)
        .join(Submission)
        .filter(Analysis.id == analysis_id, Submission.user_id == current_user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Analysis not found")
    _, s = row
    db.delete(s)
    db.commit()
    return {"message": "Analysis deleted"}
