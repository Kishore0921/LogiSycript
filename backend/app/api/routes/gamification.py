from fastapi import APIRouter, Depends
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.db.database import get_db
from app.db.models import BadgeXPLog, User
from app.services.gamification_service import BADGE_RULES, get_leaderboard

router = APIRouter(prefix="/gamification", tags=["Gamification"])


@router.get("/profile")
async def get_gamification_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    badges = (
        db.query(BadgeXPLog)
        .filter(BadgeXPLog.user_id == current_user.id, BadgeXPLog.badge_name.isnot(None))
        .order_by(desc(BadgeXPLog.created_at))
        .all()
    )
    xp = current_user.total_xp or 0
    level = current_user.level or 1
    next_level_xp = level * 100
    return {
        "total_xp": xp,
        "level": level,
        "xp_to_next_level": max(0, next_level_xp - xp),
        "streak": current_user.streak or 0,
        "badges": [
            {
                "name": b.badge_name,
                "icon": b.badge_icon,
                "unlocked_at": b.created_at,
            }
            for b in badges
        ],
    }


@router.get("/leaderboard")
async def leaderboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return {"items": get_leaderboard(db)}


@router.get("/badges")
async def list_badges(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    unlocked = {
        row[0]
        for row in db.query(BadgeXPLog.badge_name)
        .filter(BadgeXPLog.user_id == current_user.id, BadgeXPLog.badge_name.isnot(None))
        .all()
    }
    return [
        {
            "key": key,
            "name": name,
            "icon": icon,
            "description": desc_text,
            "unlocked": name in unlocked,
        }
        for key, name, icon, desc_text in BADGE_RULES
    ]
