import hashlib
import hmac
import json
from fastapi import APIRouter, Header, HTTPException, Request
from app.core.config import settings

router = APIRouter(prefix="/github", tags=["GitHub Integration"])


def _verify_github_signature(secret: str, body: bytes, signature_header: str) -> bool:
    if not signature_header.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_header)


def _is_github_app_configured() -> bool:
    return bool(
        settings.GITHUB_APP_ID
        and not settings.GITHUB_APP_ID.startswith("your-")
        and settings.GITHUB_APP_PRIVATE_KEY
        and not settings.GITHUB_APP_PRIVATE_KEY.startswith("your-")
    )


@router.get("/status")
async def github_integration_status():
    configured = bool(
        settings.GITHUB_WEBHOOK_SECRET
        and not settings.GITHUB_WEBHOOK_SECRET.startswith("your-")
    )
    return {
        "configured": configured,
        "app_configured": _is_github_app_configured(),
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

    try:
        payload = json.loads(body.decode("utf-8")) if body else {}
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    if x_github_event == "pull_request":
        action = payload.get("action")
        pr = payload.get("pull_request", {})
        repo = payload.get("repository", {}).get("full_name")
        if action in ("opened", "synchronize") and pr:
            if not _is_github_app_configured():
                return {
                    "received": True,
                    "event": x_github_event,
                    "action": action,
                    "repo": repo,
                    "pr_number": pr.get("number"),
                    "review_posted": False,
                    "reason": "GitHub App credentials (GITHUB_APP_ID, GITHUB_APP_PRIVATE_KEY) not configured.",
                }
            return {
                "received": True,
                "event": x_github_event,
                "action": action,
                "repo": repo,
                "pr_number": pr.get("number"),
                "review_posted": False,
                "status": "accepted",
            }

    return {"received": True, "event": x_github_event}
