import logging
from typing import Any, Optional
from sqlalchemy.orm import Session
from app.db.models import AuditLog

logger = logging.getLogger("logisycript.audit")


def log_action(
    db: Session,
    action: str,
    user_id: Optional[int] = None,
    resource_type: Optional[str] = None,
    resource_id: Optional[int] = None,
    details: Optional[dict[str, Any]] = None,
    result: str = "success",
    ip_address: Optional[str] = None,
) -> None:
    """Persist an audit trail entry without failing the primary request if logging errors."""
    try:
        entry = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            result=result,
            ip_address=ip_address,
        )
        db.add(entry)
        db.commit()
    except Exception as exc:
        logger.warning("Audit log write failed: %s", exc)
        db.rollback()
