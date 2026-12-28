from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Body, Depends, HTTPException, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.db.database import get_db
from app.db.models import Challenge, ChallengeStatusEnum, User
from app.schemas.schemas import ChallengeCompleteRequest, ChallengeSubmit
from app.services import execution_service
from app.services.gamification_service import award_xp, check_and_award_badges

router = APIRouter(prefix="/challenges", tags=["Challenges"])


def _serialize_challenge(c: Challenge) -> dict:
    return {
        "id": c.id,
        "analysis_id": c.analysis_id,
        "language": c.language or "Python",
        "title": c.title,
        "description": c.description,
        "difficulty": c.difficulty.value if hasattr(c.difficulty, "value") else str(c.difficulty),
        "starter_code": c.starter_code,
        "learning_objective": c.learning_objective,
        "expected_io": c.expected_io,
        "constraints": c.constraints,
        "test_cases": c.test_cases or [],
        "status": c.status.value if hasattr(c.status, "value") else str(c.status),
        "submission_code": c.submission_code,
        "created_at": c.created_at,
        "completed_at": c.completed_at,
    }


@router.get("")
async def get_challenges(
    status: str = Query("", description="Filter by Pending or Completed"),
    difficulty: str = Query("", description="Filter by Easy, Medium, or Hard"),
    language: str = Query("", description="Filter by programming language"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Challenge).filter(Challenge.user_id == current_user.id)
    if status:
        query = query.filter(Challenge.status == status)
    if difficulty:
        query = query.filter(Challenge.difficulty == difficulty)
    if language:
        query = query.filter(Challenge.language.ilike(f"%{language}%"))

    challenges = query.order_by(desc(Challenge.created_at)).all()
    return [_serialize_challenge(c) for c in challenges]


@router.get("/{challenge_id}")
async def get_challenge_detail(
    challenge_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    challenge = (
        db.query(Challenge)
        .filter(Challenge.id == challenge_id, Challenge.user_id == current_user.id)
        .first()
    )
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")
    return _serialize_challenge(challenge)


@router.post("/submit")
async def submit_challenge(
    payload: ChallengeSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    challenge = (
        db.query(Challenge)
        .filter(Challenge.id == payload.challenge_id, Challenge.user_id == current_user.id)
        .first()
    )
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")

    challenge.submission_code = payload.code
    db.commit()

    exec_result = None
    if execution_service.is_execution_configured():
        exec_result = await execution_service.execute_code(
            payload.code, challenge.language or "Python"
        )

    return {
        "message": "Solution submitted successfully",
        "challenge_id": challenge.id,
        "execution_result": exec_result,
    }


@router.post("/complete")
async def complete_challenge(
    challenge_id: Optional[int] = Query(None),
    payload: Optional[ChallengeCompleteRequest] = Body(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_id = challenge_id or (payload.challenge_id if payload else None)
    if not target_id:
        raise HTTPException(status_code=400, detail="challenge_id is required")

    challenge = (
        db.query(Challenge)
        .filter(Challenge.id == target_id, Challenge.user_id == current_user.id)
        .first()
    )
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")

    if payload and payload.code:
        challenge.submission_code = payload.code

    already_completed = challenge.status == ChallengeStatusEnum.completed
    if not already_completed:
        challenge.status = ChallengeStatusEnum.completed
        challenge.completed_at = datetime.now(timezone.utc)
        current_user.streak = (current_user.streak or 0) + 1
        db.commit()

        award_xp(
            db,
            current_user,
            "challenge_complete",
            25,
            unique_key=f"ch_{challenge.id}",
        )
        check_and_award_badges(db, current_user)
    else:
        db.commit()

    return {
        "message": "Challenge already completed" if already_completed else "Challenge marked as complete!",
        "streak": current_user.streak,
        "total_xp": current_user.total_xp,
        "level": current_user.level,
        "already_completed": already_completed,
    }
