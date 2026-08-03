import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User, Submission, Analysis, Challenge, DifficultyEnum, ChallengeStatusEnum
from app.schemas.schemas import BugVaultRequest, BugVaultLearnRequest
from app.services import ai_service
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/bugvault", tags=["Bug Vault"])

CHALLENGE_THRESHOLD = 65.0


@router.post("/analyze")
async def analyze_code(
    payload: BugVaultRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Analyze code: metrics, errors, debugged version, suggestions, complexity."""
    # Save submission
    submission = Submission(
        user_id=current_user.id,
        code=payload.code,
        language=payload.language,
        problem_statement=payload.problem_statement,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    # AI analysis
    result = await ai_service.analyze_code(
        code=payload.code,
        language=payload.language,
        problem_statement=payload.problem_statement or "",
    )

    if result.get("error"):
        raise HTTPException(status_code=503, detail=result.get("message"))

    metrics = result.get("metrics", {})
    total_score = float(metrics.get("total_score", 0))

    # Save analysis
    analysis = Analysis(
        submission_id=submission.id,
        correctness=float(metrics.get("correctness", 0)),
        readability=float(metrics.get("readability", 0)),
        maintainability=float(metrics.get("maintainability", 0)),
        efficiency=float(metrics.get("efficiency", 0)),
        total_score=total_score,
        weak_concept=result.get("weak_concept"),
        error_analysis=json.dumps(result.get("error_analysis", {})),
        debugged_code=result.get("debugged_code"),
        optimization_suggestions=json.dumps(result.get("optimization_suggestions", [])),
        time_complexity=result.get("complexity", {}).get("time"),
        space_complexity=result.get("complexity", {}).get("space"),
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    # Auto-generate micro challenge if score ≤ threshold
    micro_challenge = None
    if total_score <= CHALLENGE_THRESHOLD:
        challenge_data = await ai_service.generate_micro_challenge(
            score=total_score,
            weak_concept=result.get("weak_concept", "general programming"),
            language=payload.language,
        )
        if not challenge_data.get("error"):
            difficulty_map = {"Easy": DifficultyEnum.easy, "Medium": DifficultyEnum.medium, "Hard": DifficultyEnum.hard}
            diff = difficulty_map.get(challenge_data.get("difficulty", "Easy"), DifficultyEnum.easy)

            challenge = Challenge(
                user_id=current_user.id,
                title=challenge_data.get("title", "Practice Challenge"),
                description=challenge_data.get("description", ""),
                difficulty=diff,
                starter_code=challenge_data.get("starter_code", ""),
                learning_objective=challenge_data.get("learning_objective", ""),
                status=ChallengeStatusEnum.pending,
            )
            db.add(challenge)
            db.commit()
            db.refresh(challenge)
            micro_challenge = {
                "id": challenge.id,
                "title": challenge.title,
                "difficulty": challenge.difficulty.value,
            }

    return {
        "submission_id": submission.id,
        "analysis_id": analysis.id,
        "metrics": {
            "correctness": analysis.correctness,
            "readability": analysis.readability,
            "maintainability": analysis.maintainability,
            "efficiency": analysis.efficiency,
            "total_score": analysis.total_score,
            "justification": metrics.get("justification", ""),
        },
        "error_analysis": result.get("error_analysis", {}),
        "debugged_code": analysis.debugged_code,
        "optimization_suggestions": result.get("optimization_suggestions", []),
        "complexity": result.get("complexity", {}),
        "weak_concept": analysis.weak_concept,
        "overall_feedback": result.get("overall_feedback", ""),
        "micro_challenge_generated": micro_challenge is not None,
        "micro_challenge": micro_challenge,
    }


@router.post("/learn")
async def learn_from_errors(
    payload: BugVaultLearnRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate a conceptual learning response for the errors found in an analysis."""
    analysis = (
        db.query(Analysis)
        .join(Submission)
        .filter(
            Analysis.submission_id == payload.submission_id,
            Submission.user_id == current_user.id,
        )
        .first()
    )
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    submission = db.query(Submission).filter(Submission.id == payload.submission_id).first()
    error_data = json.loads(analysis.error_analysis or "{}")

    result = await ai_service.get_learn_from_errors(
        code=submission.code,
        language=submission.language,
        error_analysis=error_data,
    )

    # Cache the learn response
    analysis.learn_response = json.dumps(result)
    db.commit()

    return {"data": result}
