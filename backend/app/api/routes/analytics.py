import json
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.db.database import get_db
from app.db.models import Analysis, Challenge, ChallengeStatusEnum, Question, Submission, User
from app.services import ai_service

router = APIRouter(prefix="/analytics", tags=["Analytics"])


def _deterministic_recommendations(
    weak_concepts: list[str],
    mistake_categories: list[str],
    avg_score: float,
    pending_challenges: int,
) -> list[str]:
    recs: list[str] = []
    for concept in weak_concepts[:2]:
        recs.append(f"Practise '{concept}' through targeted Bug Vault exercises and Code Mentor Learn mode.")
    if "Logic Errors" in mistake_categories:
        recs.append("Trace edge cases and loop invariants before writing code to reduce logic errors.")
    if "Syntax Errors" in mistake_categories:
        recs.append("Review language syntax rules and use linting in your editor to catch syntax issues early.")
    if "Runtime Risks" in mistake_categories:
        recs.append("Add defensive checks for null/empty inputs, division by zero, and index bounds.")
    if avg_score and avg_score < 65:
        recs.append("Focus on breaking problems into small functions to boost readability and maintainability.")
    if pending_challenges > 0:
        recs.append(f"You have {pending_challenges} pending adaptive micro-challenge(s) tailored to your weak spots.")
    if not recs:
        recs.append("Submit code in Bug Vault or ask a question in Code Mentor to unlock personalized insights.")
    return recs[:5]


@router.get("")
async def get_analytics(
    days: int = Query(30, ge=7, le=365, description="Lookback window in days"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    uid = current_user.id
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    lang_rows = (
        db.query(Submission.language, func.count(Submission.id).label("count"))
        .filter(Submission.user_id == uid, Submission.created_at >= cutoff)
        .group_by(Submission.language)
        .order_by(desc("count"))
        .all()
    )
    topics_studied = [{"topic": r[0], "count": r[1]} for r in lang_rows]

    analyses = (
        db.query(Analysis)
        .join(Submission)
        .filter(Submission.user_id == uid, Analysis.created_at >= cutoff)
        .all()
    )

    mistake_tally: dict[str, int] = {}
    for a in analyses:
        if a.error_analysis:
            try:
                ea = json.loads(a.error_analysis)
                for key in ["syntax_errors", "logic_errors", "runtime_risks"]:
                    if ea.get(key):
                        label = key.replace("_", " ").title()
                        mistake_tally[label] = mistake_tally.get(label, 0) + len(ea[key])
            except Exception:
                pass

    mistake_categories = [{"category": k, "count": v} for k, v in mistake_tally.items()]

    # Weekly improvement trend
    trend = []
    today = datetime.now(timezone.utc).date()
    num_weeks = min(12, max(4, days // 7))
    for i in range(num_weeks - 1, -1, -1):
        week_start = today - timedelta(days=(i + 1) * 7)
        week_end = today - timedelta(days=i * 7)
        avg = (
            db.query(func.avg(Analysis.total_score))
            .join(Submission)
            .filter(
                Submission.user_id == uid,
                Analysis.created_at >= datetime(week_start.year, week_start.month, week_start.day),
                Analysis.created_at < datetime(week_end.year, week_end.month, week_end.day),
            )
            .scalar()
        )
        if avg is not None:
            trend.append({"week": f"W{num_weeks - i}", "avg_score": round(float(avg), 1)})

    concept_scores: dict[str, list[float]] = {}
    for a in analyses:
        if a.weak_concept:
            concept_scores.setdefault(a.weak_concept, []).append(a.total_score)

    weak_concepts = []
    strong_concepts = []
    for concept, scores in concept_scores.items():
        avg = sum(scores) / len(scores)
        if avg < 65:
            weak_concepts.append(concept)
        elif avg >= 80:
            strong_concepts.append(concept)

    total_challenges = db.query(func.count(Challenge.id)).filter(Challenge.user_id == uid).scalar() or 0
    completed_challenges = (
        db.query(func.count(Challenge.id))
        .filter(Challenge.user_id == uid, Challenge.status == ChallengeStatusEnum.completed)
        .scalar()
        or 0
    )
    pending_challenges = max(0, total_challenges - completed_challenges)

    all_langs = [r[0] for r in lang_rows]
    all_mistakes = [m["category"] for m in mistake_categories]
    avg_score_row = (
        db.query(func.avg(Analysis.total_score))
        .join(Submission)
        .filter(Submission.user_id == uid, Analysis.created_at >= cutoff)
        .scalar()
    )
    avg_score = float(avg_score_row or 0)

    recommendations: list[str] = []
    if analyses:
        recs_result = await ai_service.get_ai_recommendations(
            weak_concepts=weak_concepts[:5],
            mistake_categories=all_mistakes[:5],
            languages=all_langs[:5],
            avg_score=avg_score,
        )
        if not recs_result.get("error") and recs_result.get("recommendations"):
            recommendations = recs_result["recommendations"]

    if not recommendations:
        recommendations = _deterministic_recommendations(
            weak_concepts, all_mistakes, avg_score, pending_challenges
        )

    total_questions = (
        db.query(func.count(Question.id))
        .filter(Question.user_id == uid, Question.created_at >= cutoff)
        .scalar()
        or 0
    )

    return {
        "days": days,
        "topics_studied": topics_studied,
        "mistake_categories": mistake_categories,
        "improvement_trend": trend,
        "weak_concepts": weak_concepts,
        "strong_concepts": strong_concepts,
        "streak": current_user.streak,
        "challenge_stats": {
            "total": total_challenges,
            "completed": completed_challenges,
            "pending": pending_challenges,
            "completion_rate": round((completed_challenges / total_challenges) * 100, 1) if total_challenges else 0.0,
        },
        "activity_summary": {
            "questions": total_questions,
            "analyses": len(analyses),
            "avg_score": round(avg_score, 1),
        },
        "recommendations": recommendations,
    }
