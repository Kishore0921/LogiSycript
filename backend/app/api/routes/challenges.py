from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.database import get_db
from app.db.models import User, Challenge, ChallengeStatusEnum
from app.schemas.schemas import ChallengeSubmit
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/challenges", tags=["Challenges"])


@router.get("")
async def get_challenges(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    challenges = (
        db.query(Challenge)
        .filter(Challenge.user_id == current_user.id)
        .order_by(desc(Challenge.created_at))
        .all()
    )
    return [
        {
            "id": c.id,
            "title": c.title,
            "description": c.description,
            "difficulty": c.difficulty.value,
            "starter_code": c.starter_code,
            "learning_objective": c.learning_objective,
            "status": c.status.value,
            "created_at": c.created_at,
            "completed_at": c.completed_at,
        }
        for c in challenges
    ]


@router.post("/submit")
async def submit_challenge(
    payload: ChallengeSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    challenge = db.query(Challenge).filter(
        Challenge.id == payload.challenge_id,
        Challenge.user_id == current_user.id,
    ).first()
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")

    challenge.submission_code = payload.code
    db.commit()

    return {"message": "Solution submitted successfully", "challenge_id": challenge.id}


@router.post("/complete")
async def complete_challenge(
    challenge_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    challenge = db.query(Challenge).filter(
        Challenge.id == challenge_id,
        Challenge.user_id == current_user.id,
    ).first()
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")

    challenge.status = ChallengeStatusEnum.completed
    challenge.completed_at = datetime.utcnow()

    # Update streak
    current_user.streak = (current_user.streak or 0) + 1
    db.commit()

    return {"message": "Challenge marked as complete!", "streak": current_user.streak}
