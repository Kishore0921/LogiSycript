from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.core.security import get_password_hash, validate_password_strength, verify_password
from app.db.database import get_db
from app.db.models import RoleEnum, User
from app.schemas.schemas import PasswordChange, ProfileUpdate, UserOut
from app.services.audit_service import log_action

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("", response_model=UserOut)
async def get_profile(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


@router.put("", response_model=UserOut)
async def update_profile(
    payload: ProfileUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.name is not None:
        current_user.name = payload.name.strip()
    if payload.role is not None:
        current_user.role = RoleEnum(payload.role.value)
    db.commit()
    db.refresh(current_user)
    log_action(
        db,
        action="profile_update",
        user_id=current_user.id,
        resource_type="user",
        resource_id=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return UserOut.model_validate(current_user)


@router.put("/password")
async def change_password(
    payload: PasswordChange,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.password_hash:
        raise HTTPException(status_code=400, detail="Cannot change password for OAuth accounts")

    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect")

    ok, msg = validate_password_strength(payload.new_password)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    current_user.password_hash = get_password_hash(payload.new_password)
    db.commit()
    log_action(
        db,
        action="password_change",
        user_id=current_user.id,
        resource_type="user",
        resource_id=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {"message": "Password updated successfully"}


@router.get("/providers")
async def get_connected_providers(current_user: User = Depends(get_current_user)):
    return {
        "email_password_enabled": bool(current_user.password_hash),
        "oauth_provider": current_user.oauth_provider,
        "google_connected": current_user.oauth_provider == "google",
        "github_connected": current_user.oauth_provider == "github",
    }


@router.delete("", status_code=status.HTTP_200_OK)
async def delete_account(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    uid = current_user.id
    log_action(
        db,
        action="account_delete",
        user_id=uid,
        resource_type="user",
        resource_id=uid,
        ip_address=request.client.host if request.client else None,
    )
    db.delete(current_user)
    db.commit()
    return {"message": "Account deleted permanently"}
