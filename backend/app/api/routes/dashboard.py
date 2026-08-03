from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.db.database import get_db
from app.db.models import User, Question, Submission, Analysis, Challenge, ChallengeStatusEnum
from app.schemas.schemas import DashboardOut, UserOut, StatsOut, ActivityItem
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("")
async def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    uid = current_user.id

    # ── Stats ──────────────────────────────────────────────────
    total_questions = db.query(func.count(Question.id)).filter(Question.user_id == uid).scalar() or 0
    total_analyses = (
        db.query(func.count(Analysis.id))
        .join(Submission)
        .filter(Submission.user_id == uid)
        .scalar() or 0
    )
    avg_score_row = (
        db.query(func.avg(Analysis.total_score))
        .join(Submission)
        .filter(Submission.user_id == uid)
        .scalar()
    )
    avg_score = round(float(avg_score_row or 0), 1)

    challenges_completed = (
        db.query(func.count(Challenge.id))
        .filter(Challenge.user_id == uid, Challenge.status == ChallengeStatusEnum.completed)
        .scalar() or 0
    )

    # ── Recent Activity (last 10) ──────────────────────────────
    recent_questions = (
        db.query(Question)
        .filter(Question.user_id == uid)
        .order_by(desc(Question.created_at))
        .limit(5)
        .all()
    )
    recent_analyses = (
        db.query(Analysis, Submission)
        .join(Submission)
        .filter(Submission.user_id == uid)
        .order_by(desc(Analysis.created_at))
        .limit(5)
        .all()
    )

    activity = []
    for q in recent_questions:
        activity.append(ActivityItem(
            type="question",
            description=q.question[:80] + ("..." if len(q.question) > 80 else ""),
            created_at=q.created_at,
        ))
    for a, s in recent_analyses:
        activity.append(ActivityItem(
            type="analysis",
            description=f"{s.language} code analysis",
            created_at=a.created_at,
            score=a.total_score,
        ))

    activity.sort(key=lambda x: x.created_at, reverse=True)
    activity = activity[:10]

    # ── Weekly Activity (last 7 days) ──────────────────────────
    weekly = []
    today = datetime.utcnow().date()
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_start = datetime(day.year, day.month, day.day)
        day_end = day_start + timedelta(days=1)

        q_count = db.query(func.count(Question.id)).filter(
            Question.user_id == uid,
            Question.created_at >= day_start,
            Question.created_at < day_end,
        ).scalar() or 0

        a_count = (
            db.query(func.count(Analysis.id))
            .join(Submission)
            .filter(
                Submission.user_id == uid,
                Analysis.created_at >= day_start,
                Analysis.created_at < day_end,
            )
            .scalar() or 0
        )

        weekly.append({
            "date": day.strftime("%a"),
            "questions": q_count,
            "analyses": a_count,
            "total": q_count + a_count,
        })

    # ── Topic Distribution ────────────────────────────────────
    weak_concepts = (
        db.query(Analysis.weak_concept, func.count(Analysis.id).label("count"))
        .join(Submission)
        .filter(Submission.user_id == uid, Analysis.weak_concept.isnot(None))
        .group_by(Analysis.weak_concept)
        .order_by(desc("count"))
        .limit(6)
        .all()
    )
    topic_distribution = [{"name": wc[0], "value": wc[1]} for wc in weak_concepts]

    return {
        "user": UserOut.model_validate(current_user),
        "stats": {
            "total_questions": total_questions,
            "total_analyses": total_analyses,
            "avg_score": avg_score,
            "challenges_completed": challenges_completed,
            "streak": current_user.streak,
        },
        "recent_activity": [a.model_dump() for a in activity],
        "weekly_activity": weekly,
        "topic_distribution": topic_distribution,
    }
