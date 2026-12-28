from datetime import datetime, timezone
from typing import Dict, List, Optional
from sqlalchemy import desc, func
from sqlalchemy.orm import Session
from app.db.models import BadgeXPLog, Challenge, ChallengeStatusEnum, Submission, User

BADGE_RULES = [
    ("first_analysis", "First Analysis", "bug", "Completed your first Bug Vault code analysis"),
    ("bug_hunter_5", "Bug Hunter", "shield", "Analyzed 5+ code submissions in Bug Vault"),
    ("challenge_solver", "Challenge Solver", "target", "Completed your first adaptive micro-challenge"),
    ("high_scorer", "Clean Coder", "award", "Achieved a Metric Score of 90 or higher"),
    ("streak_3", "Streak Starter", "flame", "Reached a 3-day learning streak"),
]


def _calculate_level(total_xp: int) -> int:
    return max(1, (total_xp // 100) + 1)


def award_xp(
    db: Session,
    user: User,
    action: str,
    xp: int,
    details: Optional[dict] = None,
    unique_key: Optional[str] = None,
) -> int:
    """Award XP to a user with optional idempotency key to prevent trivial farming."""
    if xp <= 0:
        return 0
    if unique_key:
        existing = (
            db.query(BadgeXPLog)
            .filter(BadgeXPLog.user_id == user.id, BadgeXPLog.action == f"{action}:{unique_key}")
            .first()
        )
        if existing:
            return 0
        stored_action = f"{action}:{unique_key}"
    else:
        stored_action = action

    user.total_xp = (user.total_xp or 0) + xp
    user.level = _calculate_level(user.total_xp)
    db.add(
        BadgeXPLog(
            user_id=user.id,
            action=stored_action,
            xp_awarded=xp,
            details=details,
        )
    )
    db.commit()
    return xp


def check_and_award_badges(db: Session, user: User, latest_score: Optional[float] = None) -> List[str]:
    """Evaluate badge milestones for `user` and award any newly unlocked badges."""
    existing_badges = {
        row[0]
        for row in db.query(BadgeXPLog.badge_name)
        .filter(BadgeXPLog.user_id == user.id, BadgeXPLog.badge_name.isnot(None))
        .all()
    }

    unlocked: List[str] = []

    def _grant(name: str, icon: str, reason: str):
        if name not in existing_badges:
            db.add(
                BadgeXPLog(
                    user_id=user.id,
                    action="badge_unlock",
                    xp_awarded=20,
                    badge_name=name,
                    badge_icon=icon,
                    details={"reason": reason},
                )
            )
            user.total_xp = (user.total_xp or 0) + 20
            user.level = _calculate_level(user.total_xp)
            existing_badges.add(name)
            unlocked.append(name)

    analysis_count = (
        db.query(func.count(Submission.id))
        .filter(Submission.user_id == user.id)
        .scalar()
        or 0
    )
    completed_challenges = (
        db.query(func.count(Challenge.id))
        .filter(Challenge.user_id == user.id, Challenge.status == ChallengeStatusEnum.completed)
        .scalar()
        or 0
    )

    if analysis_count >= 1:
        _grant("First Analysis", "bug", "Completed first Bug Vault analysis")
    if analysis_count >= 5:
        _grant("Bug Hunter", "shield", "Completed 5 Bug Vault analyses")
    if completed_challenges >= 1:
        _grant("Challenge Solver", "target", "Completed first micro-challenge")
    if latest_score is not None and latest_score >= 90:
        _grant("Clean Coder", "award", "Achieved Metric Score >= 90")
    if (user.streak or 0) >= 3:
        _grant("Streak Starter", "flame", "Reached a 3-day streak")

    if unlocked:
        db.commit()
    return unlocked


def get_leaderboard(db: Session, limit: int = 20) -> List[Dict]:
    users = (
        db.query(User)
        .order_by(desc(User.total_xp), desc(User.streak))
        .limit(limit)
        .all()
    )
    return [
        {
            "rank": idx + 1,
            "user_id": u.id,
            "name": u.name,
            "role": u.role.value if hasattr(u.role, "value") else str(u.role),
            "total_xp": u.total_xp or 0,
            "level": u.level or 1,
            "streak": u.streak or 0,
        }
        for idx, u in enumerate(users)
    ]
