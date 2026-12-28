import hashlib
import hmac
from fastapi import APIRouter, Header, HTTPException, Request
from app.core.config import settings

router = APIRouter(prefix="/github", tags=["GitHub Integration"])


def _verify_github_signature(secret: str, body: bytes, signature_header: str) -> bool:
    if not signature_header.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_header)


@router.get("/status")
async def github_integration_status():
    configured = bool(
        settings.GITHUB_WEBHOOK_SECRET
        and not settings.GITHUB_WEBHOOK_SECRET.startswith("your-")
    )
    return {
        "configured": configured,
        "app_id_set": bool(settings.GITHUB_APP_ID and not settings.GITHUB_APP_ID.startswith("your-")),
    }


@router.post("/webhook")
async def github_webhook(
    request: Request,
    x_hub_signature_256: str = Header(default="", alias="X-Hub-Signature-256"),
    x_github_event: str = Header(default="ping", alias="X-GitHub-Event"),
):
    if not settings.GITHUB_WEBHOOK_SECRET or settings.GITHUB_WEBHOOK_SECRET.startswith("your-"):
        raise HTTPException(status_code=501, detail="GitHub webhook secret not configured")

    body = await request.body()
    if not _verify_github_signature(settings.GITHUB_WEBHOOK_SECRET, body, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid GitHub webhook signature")

    return {"received": True, "event": x_github_event}
