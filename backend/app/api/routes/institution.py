import csv
import io
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.api.dependencies import require_role
from app.db.database import get_db
from app.db.models import Analysis, Challenge, ChallengeStatusEnum, Institution, Submission, User

router = APIRouter(prefix="/institution", tags=["Institution Admin"])


class InstitutionCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    slug: str = Field(..., min_length=2, max_length=100)


class InstitutionSettingsUpdate(BaseModel):
    plagiarism_threshold: float = Field(0.85, ge=0.0, le=1.0)
    ai_detection_threshold: float = Field(0.70, ge=0.0, le=1.0)
    max_members: int = Field(100, ge=1, le=10000)


@router.get("/dashboard")
async def institution_dashboard(
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_role("institution_admin")),
):
    inst = db.query(Institution).filter(Institution.admin_id == admin_user.id).first()
    if not inst:
        return {
            "institution": None,
            "stats": {"members": 0, "avg_score": 0.0, "total_analyses": 0, "completed_challenges": 0},
        }

    members = db.query(User).filter(User.institution_id == inst.id).all()
    member_ids = [m.id for m in members]
    if member_ids:
        total_analyses = (
            db.query(func.count(Analysis.id))
            .join(Submission)
            .filter(Submission.user_id.in_(member_ids))
            .scalar()
            or 0
        )
        avg_score = (
            db.query(func.avg(Analysis.total_score))
            .join(Submission)
            .filter(Submission.user_id.in_(member_ids))
            .scalar()
            or 0.0
        )
        completed_challenges = (
            db.query(func.count(Challenge.id))
            .filter(Challenge.user_id.in_(member_ids), Challenge.status == ChallengeStatusEnum.completed)
            .scalar()
            or 0
        )
    else:
        total_analyses = 0
        avg_score = 0.0
        completed_challenges = 0

    return {
        "institution": {
            "id": inst.id,
            "name": inst.name,
            "slug": inst.slug,
            "plagiarism_threshold": inst.plagiarism_threshold,
            "ai_detection_threshold": inst.ai_detection_threshold,
            "max_members": inst.max_members,
        },
        "stats": {
            "members": len(members),
            "avg_score": round(float(avg_score), 1),
            "total_analyses": total_analyses,
            "completed_challenges": completed_challenges,
        },
    }


@router.post("/setup")
async def create_institution(
    payload: InstitutionCreate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_role("institution_admin")),
):
    existing = db.query(Institution).filter(Institution.slug == payload.slug.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Institution slug already exists")
    inst = Institution(name=payload.name.strip(), slug=payload.slug.lower(), admin_id=admin_user.id)
    db.add(inst)
    db.commit()
    db.refresh(inst)
    admin_user.institution_id = inst.id
    db.commit()
    return {"id": inst.id, "name": inst.name, "slug": inst.slug}


@router.get("/members")
async def list_members(
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_role("institution_admin")),
):
    inst = db.query(Institution).filter(Institution.admin_id == admin_user.id).first()
    if not inst:
        return []
    members = db.query(User).filter(User.institution_id == inst.id).all()
    return [
        {
            "id": m.id,
            "name": m.name,
            "email": m.email,
            "role": m.role.value if hasattr(m.role, "value") else str(m.role),
            "streak": m.streak,
            "total_xp": m.total_xp,
        }
        for m in members
    ]


@router.put("/settings")
async def update_settings(
    payload: InstitutionSettingsUpdate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_role("institution_admin")),
):
    inst = db.query(Institution).filter(Institution.admin_id == admin_user.id).first()
    if not inst:
        raise HTTPException(status_code=404, detail="Institution not found")
    inst.plagiarism_threshold = payload.plagiarism_threshold
    inst.ai_detection_threshold = payload.ai_detection_threshold
    inst.max_members = payload.max_members
    db.commit()
    return {"message": "Institution settings updated"}


@router.get("/export/csv")
async def export_members_csv(
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_role("institution_admin")),
):
    inst = db.query(Institution).filter(Institution.admin_id == admin_user.id).first()
    members = db.query(User).filter(User.institution_id == inst.id).all() if inst else []

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Name", "Email", "Role", "Streak", "Total XP"])
    for m in members:
        writer.writerow([m.id, m.name, m.email, m.role.value if hasattr(m.role, "value") else m.role, m.streak, m.total_xp])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=institution_members.csv"},
    )
