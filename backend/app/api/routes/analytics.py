import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.db.database import get_db
from app.db.models import User, Question, Submission, Analysis
from app.api.dependencies import get_current_user
from app.services import ai_service

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("")
async def get_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    uid = current_user.id

    # ── Languages used ────────────────────────────────────────
    lang_rows = (
        db.query(Submission.language, func.count(Submission.id).label("count"))
        .filter(Submission.user_id == uid)
        .group_by(Submission.language)
        .order_by(desc("count"))
        .all()
    )
    topics_studied = [{"topic": r[0], "count": r[1]} for r in lang_rows]

    # ── Mistake categories from error_analysis ─────────────────
    analyses = (
        db.query(Analysis)
        .join(Submission)
        .filter(Submission.user_id == uid)
        .all()
    )

    mistake_tally = {}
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

    # ── Improvement trend (weekly avg score) ──────────────────
    from datetime import datetime, timedelta
    trend = []
    today = datetime.utcnow().date()
    for i in range(7, -1, -1):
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
            trend.append({
                "week": f"W{8 - i}",
                "avg_score": round(float(avg), 1),
            })

    # ── Weak & strong concepts ────────────────────────────────
    concept_scores = {}
    for a in analyses:
        if a.weak_concept:
            if a.weak_concept not in concept_scores:
                concept_scores[a.weak_concept] = []
            concept_scores[a.weak_concept].append(a.total_score)

    weak_concepts = []
    strong_concepts = []
    for concept, scores in concept_scores.items():
        avg = sum(scores) / len(scores)
        if avg < 60:
            weak_concepts.append(concept)
        elif avg >= 80:
            strong_concepts.append(concept)

    # ── AI Recommendations ────────────────────────────────────
    all_langs = [r[0] for r in lang_rows]
    all_mistakes = [m["category"] for m in mistake_categories]
    avg_score_row = (
        db.query(func.avg(Analysis.total_score))
        .join(Submission)
        .filter(Submission.user_id == uid)
        .scalar()
    )
    avg_score = float(avg_score_row or 0)

    recs_result = await ai_service.get_ai_recommendations(
        weak_concepts=weak_concepts[:5],
        mistake_categories=all_mistakes[:5],
        languages=all_langs[:5],
        avg_score=avg_score,
    )
    recommendations = recs_result.get("recommendations", [
        "Keep practicing regularly to build your programming skills.",
        "Review the concepts related to your most common errors.",
        "Try completing the micro-challenges in your dashboard.",
    ])

    return {
        "topics_studied": topics_studied,
        "mistake_categories": mistake_categories,
        "improvement_trend": trend,
        "weak_concepts": weak_concepts,
        "strong_concepts": strong_concepts,
        "streak": current_user.streak,
        "recommendations": recommendations,
    }
