import logging
from typing import Optional
from sqlalchemy.orm import Session
from app.db.models import Notification, NotificationTypeEnum

logger = logging.getLogger("logisycript.notifications")


def create_in_app_notification(
    db: Session,
    user_id: int,
    notif_type: NotificationTypeEnum,
    title: str,
    message: str,
    link: Optional[str] = None,
) -> Optional[Notification]:
    try:
        notif = Notification(
            user_id=user_id,
            type=notif_type,
            title=title,
            message=message,
            link=link,
            is_read=False,
        )
        db.add(notif)
        db.commit()
        db.refresh(notif)
        return notif
    except Exception as exc:
        logger.warning("Failed to create notification: %s", exc)
        db.rollback()
        return None
