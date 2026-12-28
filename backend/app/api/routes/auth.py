import httpx
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    hash_token,
    validate_password_strength,
    verify_password,
)
from app.db.database import get_db
from app.db.models import RefreshToken, RoleEnum, User
from app.schemas.schemas import (
    LoginRequest,
    LogoutRequest,
    OAuthRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserOut,
)
from app.services.audit_service import log_action

router = APIRouter(tags=["Authentication"])


def _issue_tokens(db: Session, user: User) -> TokenResponse:
    access_token = create_access_token({"sub": str(user.id)})
    raw_refresh, token_hash, expires_at = create_refresh_token({"sub": str(user.id)})
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
            revoked=False,
        )
    )
    db.commit()
    return TokenResponse(
        access_token=access_token,
        refresh_token=raw_refresh,
        user=UserOut.model_validate(user),
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    ok, msg = validate_password_strength(payload.password)
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)

    normalized_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    user = User(
        name=payload.name.strip(),
        email=normalized_email,
        password_hash=get_password_hash(payload.password),
        role=RoleEnum(payload.role.value),
        streak=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    tokens = _issue_tokens(db, user)
    log_action(
        db,
        action="user_register",
        user_id=user.id,
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host if request.client else None,
    )
    return tokens


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not user.password_hash or not verify_password(payload.password, user.password_hash):
        log_action(
            db,
            action="user_login_failed",
            details={"email": normalized_email},
            result="failure",
            ip_address=request.client.host if request.client else None,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    tokens = _issue_tokens(db, user)
    log_action(
        db,
        action="user_login",
        user_id=user.id,
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host if request.client else None,
    )
    return tokens


@router.post("/refresh", response_model=TokenResponse)
async def refresh_access_token(payload: RefreshTokenRequest, db: Session = Depends(get_db)):
    """Rotate refresh token and issue a fresh access + refresh token pair."""
    decoded = decode_token(payload.refresh_token, expected_type="refresh")
    if not decoded or not decoded.get("sub"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    token_hash = hash_token(payload.refresh_token)
    stored = (
        db.query(RefreshToken)
        .filter(RefreshToken.token_hash == token_hash, RefreshToken.revoked == False)  # noqa: E712
        .first()
    )
    if not stored:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token revoked or not found")

    expires_at = stored.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        stored.revoked = True
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired")

    # Revoke old refresh token (rotation)
    stored.revoked = True
    user = db.query(User).filter(User.id == int(decoded["sub"])).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return _issue_tokens(db, user)


@router.post("/logout")
async def logout(payload: LogoutRequest = LogoutRequest(), db: Session = Depends(get_db)):
    """Revoke refresh token if supplied."""
    if payload.refresh_token:
        token_hash = hash_token(payload.refresh_token)
        stored = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()
        if stored:
            stored.revoked = True
            db.commit()
    return {"message": "Logged out successfully"}


@router.post("/oauth/google", response_model=TokenResponse)
async def google_oauth(payload: OAuthRequest, db: Session = Depends(get_db)):
    """Exchange Google OAuth code for user info and return JWT."""
    is_placeholder = not settings.GOOGLE_CLIENT_ID or settings.GOOGLE_CLIENT_ID == "your-google-client-id"
    if is_placeholder:
        if not settings.ALLOW_MOCK_OAUTH or settings.ENVIRONMENT.lower() == "production":
            raise HTTPException(status_code=501, detail="Google OAuth is not configured")
        return await _oauth_login_or_create(
            db=db,
            provider="google",
            oauth_id="mock-google-id-123",
            email="mock-google-user@example.com",
            name="Mock Google User",
            avatar_url="https://ui-avatars.com/api/?name=Mock+Google+User",
        )

    async with httpx.AsyncClient(timeout=15.0) as client:
        token_resp = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": payload.code,
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "redirect_uri": payload.redirect_uri or f"{settings.FRONTEND_URL}/auth/google/callback",
                "grant_type": "authorization_code",
            },
        )
        if token_resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to exchange Google code")

        access_token = token_resp.json().get("access_token")
        user_resp = await client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if user_resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to fetch Google user info")

        google_user = user_resp.json()

    return await _oauth_login_or_create(
        db=db,
        provider="google",
        oauth_id=google_user["id"],
        email=google_user["email"],
        name=google_user.get("name", google_user["email"].split("@")[0]),
        avatar_url=google_user.get("picture"),
    )


@router.post("/oauth/github", response_model=TokenResponse)
async def github_oauth(payload: OAuthRequest, db: Session = Depends(get_db)):
    """Exchange GitHub OAuth code for user info and return JWT."""
    is_placeholder = (
        not settings.GITHUB_CLIENT_ID
        or settings.GITHUB_CLIENT_ID in {"your-github-client-id", "Ov23liJhI7jAoTGbLzN0"}
    )
    if is_placeholder:
        if not settings.ALLOW_MOCK_OAUTH or settings.ENVIRONMENT.lower() == "production":
            raise HTTPException(status_code=501, detail="GitHub OAuth is not configured")
        return await _oauth_login_or_create(
            db=db,
            provider="github",
            oauth_id="mock-github-id-456",
            email="mock-github-user@example.com",
            name="Mock GitHub User",
            avatar_url="https://ui-avatars.com/api/?name=Mock+GitHub+User",
        )

    async with httpx.AsyncClient(timeout=15.0) as client:
        token_resp = await client.post(
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data={
                "client_id": settings.GITHUB_CLIENT_ID,
                "client_secret": settings.GITHUB_CLIENT_SECRET,
                "code": payload.code,
            },
        )
        gh_token = token_resp.json().get("access_token")
        if not gh_token:
            raise HTTPException(status_code=400, detail="Failed to exchange GitHub code")

        user_resp = await client.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {gh_token}"},
        )
        gh_user = user_resp.json()

        email = gh_user.get("email")
        if not email:
            email_resp = await client.get(
                "https://api.github.com/user/emails",
                headers={"Authorization": f"Bearer {gh_token}"},
            )
            emails = email_resp.json()
            primary = next((e for e in emails if isinstance(e, dict) and e.get("primary")), None)
            email = primary["email"] if primary else f"{gh_user['login']}@github.local"

    return await _oauth_login_or_create(
        db=db,
        provider="github",
        oauth_id=str(gh_user["id"]),
        email=email,
        name=gh_user.get("name") or gh_user.get("login", email.split("@")[0]),
        avatar_url=gh_user.get("avatar_url"),
    )


async def _oauth_login_or_create(
    db: Session,
    provider: str,
    oauth_id: str,
    email: str,
    name: str,
    avatar_url: str = None,
) -> TokenResponse:
    normalized_email = email.strip().lower()
    user = db.query(User).filter(
        User.oauth_provider == provider,
        User.oauth_id == oauth_id,
    ).first()

    if not user:
        user = db.query(User).filter(User.email == normalized_email).first()
        if user:
            user.oauth_provider = provider
            user.oauth_id = oauth_id
            if not user.avatar_url and avatar_url:
                user.avatar_url = avatar_url
            db.commit()
        else:
            user = User(
                name=name,
                email=normalized_email,
                oauth_provider=provider,
                oauth_id=oauth_id,
                avatar_url=avatar_url,
                role=RoleEnum.student,
                streak=0,
            )
            db.add(user)
            db.commit()
            db.refresh(user)

    return _issue_tokens(db, user)
