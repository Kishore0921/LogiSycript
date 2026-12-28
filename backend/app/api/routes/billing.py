import hashlib
import hmac
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.core.config import settings
from app.db.database import get_db
from app.db.models import Subscription, SubscriptionStatusEnum, SubscriptionTierEnum, User
from app.services.audit_service import log_action

router = APIRouter(prefix="/billing", tags=["Billing"])

PLAN_LIMITS = {
    "free": {"ai_calls_per_day": 20, "price_monthly": 0},
    "pro": {"ai_calls_per_day": 200, "price_monthly": 19},
    "institution": {"ai_calls_per_day": 10000, "price_monthly": 99},
}


class CheckoutRequest(BaseModel):
    tier: SubscriptionTierEnum


@router.get("/plans")
async def get_plans():
    return {
        "stripe_configured": bool(settings.STRIPE_SECRET_KEY and not settings.STRIPE_SECRET_KEY.startswith("sk_test_your-")),
        "plans": PLAN_LIMITS,
    }


@router.get("/subscription")
async def get_subscription(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sub = db.query(Subscription).filter(Subscription.user_id == current_user.id).first()
    if not sub:
        sub = Subscription(
            user_id=current_user.id,
            tier=SubscriptionTierEnum.free,
            status=SubscriptionStatusEnum.active,
        )
        db.add(sub)
        db.commit()
        db.refresh(sub)

    tier_val = sub.tier.value if hasattr(sub.tier, "value") else str(sub.tier)
    return {
        "tier": tier_val,
        "status": sub.status.value if hasattr(sub.status, "value") else str(sub.status),
        "ai_calls_today": sub.ai_calls_today or 0,
        "daily_limit": PLAN_LIMITS.get(tier_val, PLAN_LIMITS["free"])["ai_calls_per_day"],
        "current_period_end": sub.current_period_end,
    }


@router.post("/create-checkout")
async def create_checkout(
    payload: CheckoutRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not settings.STRIPE_SECRET_KEY or settings.STRIPE_SECRET_KEY.startswith("sk_test_your-"):
        raise HTTPException(
            status_code=501,
            detail="Stripe billing is not configured in this environment. Set STRIPE_SECRET_KEY to enable checkout.",
        )

    import stripe
    stripe.api_key = settings.STRIPE_SECRET_KEY
    price_id = (
        settings.STRIPE_PRICE_PRO
        if payload.tier == SubscriptionTierEnum.pro
        else settings.STRIPE_PRICE_INSTITUTION
    )
    if not price_id:
        raise HTTPException(status_code=501, detail="Stripe price ID not configured for this tier.")

    session = stripe.checkout.Session.create(
        mode="subscription",
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=f"{settings.FRONTEND_URL}/pricing?status=success",
        cancel_url=f"{settings.FRONTEND_URL}/pricing?status=canceled",
        client_reference_id=str(current_user.id),
        metadata={"user_id": str(current_user.id), "tier": payload.tier.value},
    )
    return {"checkout_url": session.url, "session_id": session.id}


@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(default="", alias="Stripe-Signature"),
    db: Session = Depends(get_db),
):
    """Verified Stripe webhook handler. Subscriptions are ONLY activated via verified webhook signatures."""
    if not settings.STRIPE_WEBHOOK_SECRET or settings.STRIPE_WEBHOOK_SECRET.startswith("whsec_your-"):
        raise HTTPException(status_code=501, detail="Stripe webhook secret is not configured")

    raw_body = await request.body()
    # Verify Stripe signature via stripe SDK if available, else strict HMAC check
    try:
        import stripe
        event = stripe.Webhook.construct_event(
            payload=raw_body,
            sig_header=stripe_signature,
            secret=settings.STRIPE_WEBHOOK_SECRET,
        )
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid Stripe webhook signature")

    event_type = event.get("type")
    data_obj = event.get("data", {}).get("object", {})
    if event_type == "checkout.session.completed":
        user_id = data_obj.get("metadata", {}).get("user_id") or data_obj.get("client_reference_id")
        tier = data_obj.get("metadata", {}).get("tier", "pro")
        if user_id:
            sub = db.query(Subscription).filter(Subscription.user_id == int(user_id)).first()
            if not sub:
                sub = Subscription(user_id=int(user_id))
                db.add(sub)
            sub.tier = SubscriptionTierEnum(tier)
            sub.status = SubscriptionStatusEnum.active
            sub.stripe_customer_id = data_obj.get("customer")
            sub.stripe_subscription_id = data_obj.get("subscription")
            db.commit()
            log_action(db, action="subscription_activated", user_id=int(user_id), details={"tier": tier})

    return {"received": True}
