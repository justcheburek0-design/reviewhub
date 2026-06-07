"""Webhook API routes."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.config import settings
from app.core.security import verify_webhook_signature
from loguru import logger

router = APIRouter()


@router.post("/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhook events."""
    payload = await request.body()
    signature = request.headers.get("stripe-signature", "")

    if not settings.STRIPE_SECRET_KEY:
        raise HTTPException(status_code=503, detail="Stripe not configured")

    import stripe
    stripe.api_key = settings.STRIPE_SECRET_KEY

    try:
        event = stripe.Webhook.construct_event(
            payload, signature, settings.STRIPE_WEBHOOK_SECRET
        )
    except Exception as e:
        logger.error(f"Stripe webhook verification failed: {e}")
        raise HTTPException(status_code=400, detail="Invalid signature")

    event_type = event["type"]
    data = event["data"]["object"]

    logger.info(f"Stripe webhook: {event_type}")

    if event_type == "customer.subscription.updated":
        logger.info(f"Subscription updated: {data.get('id')}")
    elif event_type == "customer.subscription.deleted":
        logger.info(f"Subscription cancelled: {data.get('id')}")
    elif event_type == "invoice.paid":
        logger.info(f"Invoice paid: {data.get('id')}")
    elif event_type == "invoice.payment_failed":
        logger.warning(f"Invoice payment failed: {data.get('id')}")

    return {"status": "ok"}


@router.post("/review")
async def review_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    """Receive reviews from external sources via webhook."""
    from app.services.review_service import ReviewService
    payload = await request.json()

    review_service = ReviewService(db)

    org_id = payload.get("organization_id")
    review_data = payload.get("review", {})

    if not org_id:
        raise HTTPException(status_code=400, detail="Missing organization_id")

    from app.schemas.review import ReviewCreate
    try:
        data = ReviewCreate(**review_data)
        review = await review_service.create_review(
            int(org_id), data, source=payload.get("source", "webhook")
        )
        return {"status": "ok", "review_id": review.id}
    except Exception as e:
        logger.error(f"Webhook review creation failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))
