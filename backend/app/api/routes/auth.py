from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User
from app.core.security import verify_password, get_password_hash, create_access_token
from app.schemas.schemas import RegisterRequest, LoginRequest, TokenResponse, UserOut, OAuthRequest
import httpx

router = APIRouter(tags=["Authentication"])


@router.post("/register", response_model=TokenResponse)
async def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    # Check duplicate email
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    user = User(
        name=payload.name,
        email=payload.email,
        password_hash=get_password_hash(payload.password),
        role=payload.role,
        streak=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/oauth/google", response_model=TokenResponse)
async def google_oauth(payload: OAuthRequest, db: Session = Depends(get_db)):
    """Exchange Google OAuth code for user info and return JWT."""
    from app.core.config import settings

    if not settings.GOOGLE_CLIENT_ID or settings.GOOGLE_CLIENT_ID == "your-google-client-id":
        # MOCK OAUTH FLOW FOR LOCAL DEVELOPMENT
        print("Using Mock Google OAuth flow since no real Client ID was found.")
        return await _oauth_login_or_create(
            db=db,
            provider="google",
            oauth_id="mock-google-id-123",
            email="mock-google-user@example.com",
            name="Mock Google User",
            avatar_url="https://ui-avatars.com/api/?name=Mock+Google+User",
        )

    # Exchange code for token
    async with httpx.AsyncClient() as client:
        token_resp = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": payload.code,
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "redirect_uri": payload.redirect_uri,
                "grant_type": "authorization_code",
            },
        )
        if token_resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to exchange Google code")

        token_data = token_resp.json()
        access_token = token_data.get("access_token")

        # Fetch user info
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
    from app.core.config import settings

    if not settings.GITHUB_CLIENT_ID or settings.GITHUB_CLIENT_ID == "your-github-client-id" or settings.GITHUB_CLIENT_ID == "Ov23liJhI7jAoTGbLzN0":
        # MOCK OAUTH FLOW FOR LOCAL DEVELOPMENT
        print("Using Mock GitHub OAuth flow since no real Client ID was found.")
        return await _oauth_login_or_create(
            db=db,
            provider="github",
            oauth_id="mock-github-id-456",
            email="mock-github-user@example.com",
            name="Mock GitHub User",
            avatar_url="https://ui-avatars.com/api/?name=Mock+GitHub+User",
        )

    async with httpx.AsyncClient() as client:
        token_resp = await client.post(
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data={
                "client_id": settings.GITHUB_CLIENT_ID,
                "client_secret": settings.GITHUB_CLIENT_SECRET,
                "code": payload.code,
            },
        )
        token_data = token_resp.json()
        gh_token = token_data.get("access_token")
        if not gh_token:
            raise HTTPException(status_code=400, detail="Failed to exchange GitHub code")

        # Fetch user info
        user_resp = await client.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {gh_token}"},
        )
        gh_user = user_resp.json()

        # Fetch primary email if not public
        email = gh_user.get("email")
        if not email:
            email_resp = await client.get(
                "https://api.github.com/user/emails",
                headers={"Authorization": f"Bearer {gh_token}"},
            )
            emails = email_resp.json()
            primary = next((e for e in emails if e.get("primary")), None)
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
    # Try find by OAuth id first
    user = db.query(User).filter(
        User.oauth_provider == provider,
        User.oauth_id == oauth_id,
    ).first()

    if not user:
        # Try find by email
        user = db.query(User).filter(User.email == email).first()
        if user:
            # Link OAuth to existing account
            user.oauth_provider = provider
            user.oauth_id = oauth_id
            if not user.avatar_url and avatar_url:
                user.avatar_url = avatar_url
            db.commit()
        else:
            # Create new user
            user = User(
                name=name,
                email=email,
                oauth_provider=provider,
                oauth_id=oauth_id,
                avatar_url=avatar_url,
                role="student",
                streak=0,
            )
            db.add(user)
            db.commit()
            db.refresh(user)

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))
