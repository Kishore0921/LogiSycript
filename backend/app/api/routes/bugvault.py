import json
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.db.database import get_db
from app.db.models import (
    Analysis,
    Bug,
    BugSeverityEnum,
    Challenge,
    ChallengeStatusEnum,
    DifficultyEnum,
    ExecutionResult,
    NotificationTypeEnum,
    Submission,
    User,
)
from app.schemas.schemas import BugVaultLearnRequest, BugVaultRequest
from app.services import ai_service, execution_service, rag_service
from app.services.audit_service import log_action
from app.services.gamification_service import award_xp, check_and_award_badges
from app.services.notification_service import create_in_app_notification

router = APIRouter(prefix="/bugvault", tags=["Bug Vault"])

CHALLENGE_THRESHOLD = 65.0


def _clamp_metric(val: float) -> float:
    try:
        return round(max(0.0, min(25.0, float(val))), 1)
    except (TypeError, ValueError):
        return 0.0


@router.post("/analyze")
async def analyze_code(
    payload: BugVaultRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Analyze code: deterministic backend-calculated Metric Score, static AI review, optional isolated execution, and adaptive micro-challenge generation."""
    submission = Submission(
        user_id=current_user.id,
        code=payload.code,
        language=payload.language,
        problem_statement=payload.problem_statement,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    result = await ai_service.analyze_code(
        code=payload.code,
        language=payload.language,
        problem_statement=payload.problem_statement or "",
    )

    if result.get("error"):
        log_action(
            db,
            action="bugvault_analyze",
            user_id=current_user.id,
            resource_type="submission",
            resource_id=submission.id,
            result="failure",
            details={"error": result.get("message")},
            ip_address=request.client.host if request.client else None,
        )
        raise HTTPException(status_code=503, detail=result.get("message"))

    provider_used = result.pop("_provider_used", None)
    latency_ms = result.pop("_latency_ms", None)

    # Backend-enforced Metric Score calculation (never blindly trust AI's total_score)
    raw_metrics = result.get("metrics", {})
    correctness = _clamp_metric(raw_metrics.get("correctness", 0))
    readability = _clamp_metric(raw_metrics.get("readability", 0))
    maintainability = _clamp_metric(raw_metrics.get("maintainability", 0))
    efficiency = _clamp_metric(raw_metrics.get("efficiency", 0))
    total_score = round(correctness + readability + maintainability + efficiency, 1)

    analysis = Analysis(
        submission_id=submission.id,
        correctness=correctness,
        readability=readability,
        maintainability=maintainability,
        efficiency=efficiency,
        total_score=total_score,
        weak_concept=result.get("weak_concept") or "General Programming",
        error_analysis=json.dumps(result.get("error_analysis", {})),
        debugged_code=result.get("debugged_code"),
        optimization_suggestions=json.dumps(result.get("optimization_suggestions", [])),
        time_complexity=result.get("complexity", {}).get("time"),
        space_complexity=result.get("complexity", {}).get("space"),
        ai_provider_used=provider_used,
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    # Persist normalized Bug rows
    err_data = result.get("error_analysis", {}) or {}
    severity_map = {
        "syntax_errors": BugSeverityEnum.syntax,
        "logic_errors": BugSeverityEnum.logic,
        "runtime_risks": BugSeverityEnum.runtime,
    }
    for key, sev in severity_map.items():
        for desc_text in err_data.get(key, []) or []:
            if desc_text:
                db.add(Bug(analysis_id=analysis.id, severity=sev, description=str(desc_text)))
    db.commit()

    # Optional isolated execution (strictly separated from static AI analysis)
    exec_output = None
    if payload.run_execution:
        exec_output = await execution_service.execute_code(payload.code, payload.language)
        if exec_output.get("executed"):
            db.add(
                ExecutionResult(
                    submission_id=submission.id,
                    stdout=exec_output.get("stdout"),
                    stderr=exec_output.get("stderr"),
                    exit_code=exec_output.get("exit_code"),
                    runtime_ms=exec_output.get("runtime_ms"),
                    memory_kb=exec_output.get("memory_kb"),
                    language=payload.language,
                    timed_out=bool(exec_output.get("timed_out")),
                    executor=exec_output.get("executor"),
                )
            )
            db.commit()

    # Index for user-isolated RAG retrieval
    rag_service.index_submission_metadata(
        db=db,
        user_id=current_user.id,
        submission_id=submission.id,
        weak_concept=analysis.weak_concept,
        language=payload.language,
    )

    # Auto-generate adaptive micro-challenge if score <= 65% (no duplicate for same analysis)
    micro_challenge = None
    if total_score <= CHALLENGE_THRESHOLD:
        existing_challenge = (
            db.query(Challenge)
            .filter(Challenge.analysis_id == analysis.id, Challenge.user_id == current_user.id)
            .first()
        )
        if not existing_challenge:
            similar_mistakes = rag_service.retrieve_user_similar_mistakes(
                db=db,
                user_id=current_user.id,
                weak_concept=analysis.weak_concept,
                language=payload.language,
            )
            rag_context = rag_service.build_personalized_context(similar_mistakes)
            challenge_data = await ai_service.generate_micro_challenge(
                score=total_score,
                weak_concept=analysis.weak_concept,
                language=payload.language,
                rag_context=rag_context,
            )
            if not challenge_data.get("error"):
                difficulty_map = {
                    "Easy": DifficultyEnum.easy,
                    "Medium": DifficultyEnum.medium,
                    "Hard": DifficultyEnum.hard,
                }
                diff = difficulty_map.get(challenge_data.get("difficulty", "Easy"), DifficultyEnum.easy)
                challenge = Challenge(
                    user_id=current_user.id,
                    analysis_id=analysis.id,
                    language=payload.language,
                    title=challenge_data.get("title", "Practice Challenge"),
                    description=challenge_data.get("description", ""),
                    difficulty=diff,
                    starter_code=challenge_data.get("starter_code", ""),
                    learning_objective=challenge_data.get("learning_objective", ""),
                    expected_io=challenge_data.get("expected_io"),
                    constraints=challenge_data.get("constraints"),
                    test_cases=challenge_data.get("test_cases"),
                    status=ChallengeStatusEnum.pending,
                )
                db.add(challenge)
                db.commit()
                db.refresh(challenge)
                micro_challenge = {
                    "id": challenge.id,
                    "title": challenge.title,
                    "difficulty": challenge.difficulty.value,
                    "language": challenge.language,
                }
                create_in_app_notification(
                    db=db,
                    user_id=current_user.id,
                    notif_type=NotificationTypeEnum.challenge_available,
                    title="New Micro-Challenge Unlocked",
                    message=f"Practice '{challenge.title}' to strengthen {analysis.weak_concept}.",
                    link=f"/challenges/{challenge.id}",
                )

    award_xp(db, current_user, "analysis_submit", 10, unique_key=f"sub_{submission.id}")
    unlocked_badges = check_and_award_badges(db, current_user, latest_score=total_score)
    log_action(
        db,
        action="bugvault_analyze",
        user_id=current_user.id,
        resource_type="analysis",
        resource_id=analysis.id,
        details={"score": total_score, "provider": provider_used, "latency_ms": latency_ms},
        ip_address=request.client.host if request.client else None,
    )

    return {
        "submission_id": submission.id,
        "analysis_id": analysis.id,
        "analysis_mode": "static_ai_analysis",
        "metrics": {
            "correctness": analysis.correctness,
            "readability": analysis.readability,
            "maintainability": analysis.maintainability,
            "efficiency": analysis.efficiency,
            "total_score": analysis.total_score,
            "justification": raw_metrics.get("justification", ""),
        },
        "error_analysis": result.get("error_analysis", {}),
        "debugged_code": analysis.debugged_code,
        "optimization_suggestions": result.get("optimization_suggestions", []),
        "complexity": result.get("complexity", {}),
        "weak_concept": analysis.weak_concept,
        "overall_feedback": result.get("overall_feedback", ""),
        "execution_result": exec_output,
        "micro_challenge_generated": micro_challenge is not None,
        "micro_challenge": micro_challenge,
        "unlocked_badges": unlocked_badges,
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
    if result.get("error"):
        raise HTTPException(status_code=503, detail=result.get("message"))

    result.pop("_provider_used", None)
    result.pop("_latency_ms", None)

    analysis.learn_response = json.dumps(result)
    db.commit()

    return {"data": result}
