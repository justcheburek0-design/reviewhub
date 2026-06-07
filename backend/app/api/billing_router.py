"""Billing and subscription API routes."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.subscription import (
    PlanResponse, SubscriptionResponse, CheckoutSessionRequest,
    CheckoutSessionResponse, PortalSessionRequest, PortalSessionResponse,
    InvoiceResponse,
)
from app.core.dependencies import get_current_active_user
from app.core.config import settings
from loguru import logger

router = APIRouter()


def get_subscription_service(db: AsyncSession = Depends(get_db)):
    from app.services.subscription_service import SubscriptionService
    return SubscriptionService(db)


def get_org_id(current_user: dict = Depends(get_current_active_user)) -> int:
    return current_user.get("organization_id", 1)


@router.get("/plans", response_model=list[PlanResponse])
async def list_plans(
    service=Depends(get_subscription_service),
):
    """List available plans."""
    plans = await service.get_plans()
    return [PlanResponse.model_validate(p) for p in plans]


@router.get("/subscription", response_model=SubscriptionResponse)
async def get_subscription(
    org_id: int = Depends(get_org_id),
    service=Depends(get_subscription_service),
):
    """Get current subscription."""
    sub = await service.get_subscription(org_id)
    if not sub:
        raise HTTPException(status_code=404, detail="No subscription found")
    return SubscriptionResponse.model_validate(sub)


@router.post("/checkout", response_model=CheckoutSessionResponse)
async def create_checkout(
    data: CheckoutSessionRequest,
    org_id: int = Depends(get_org_id),
    service=Depends(get_subscription_service),
):
    """Create Stripe checkout session."""
    if not settings.STRIPE_SECRET_KEY:
        raise HTTPException(status_code=503, detail="Payments not configured")

    try:
        import stripe
        stripe.api_key = settings.STRIPE_SECRET_KEY

        plans = {p.slug: p for p in await service.get_plans()}
        plan = plans.get(data.plan_slug)
        if not plan:
            raise HTTPException(status_code=404, detail="Plan not found")

        price_id = (plan.stripe_price_id_monthly if data.interval == "monthly"
                     else plan.stripe_price_id_yearly)
        if not price_id:
            raise HTTPException(status_code=400, detail="Plan price not configured")

        session = stripe.checkout.Session.create(
            success_url=data.success_url,
            cancel_url=data.cancel_url,
            mode="subscription",
            line_items=[{"price": price_id, "quantity": 1}],
            metadata={"organization_id": str(org_id), "plan_id": str(plan.id)},
        )
        return CheckoutSessionResponse(checkout_url=session.url, session_id=session.id)
    except Exception as e:
        logger.error(f"Checkout error: {e}")
        raise HTTPException(status_code=500, detail="Payment processing error")


@router.post("/portal", response_model=PortalSessionResponse)
async def customer_portal(
    data: PortalSessionRequest,
    org_id: int = Depends(get_org_id),
    service=Depends(get_subscription_service),
):
    """Open Stripe customer portal."""
    if not settings.STRIPE_SECRET_KEY:
        raise HTTPException(status_code=503, detail="Payments not configured")

    sub = await service.get_subscription(org_id)
    if not sub or not sub.stripe_customer_id:
        raise HTTPException(status_code=404, detail="No subscription found")

    import stripe
    stripe.api_key = settings.STRIPE_SECRET_KEY
    session = stripe.billing_portal.Session.create(
        customer=sub.stripe_customer_id,
        return_url=data.return_url,
    )
    return PortalSessionResponse(portal_url=session.url)


@router.get("/invoices", response_model=list[InvoiceResponse])
async def list_invoices(
    org_id: int = Depends(get_org_id),
    service=Depends(get_subscription_service),
):
    """List invoices."""
    invoices = await service.get_invoices(org_id)
    return [InvoiceResponse.model_validate(inv) for inv in invoices]


@router.get("/limits")
async def check_limits(
    org_id: int = Depends(get_org_id),
    service=Depends(get_subscription_service),
):
    """Check plan limits."""
    return await service.check_limits(org_id)
