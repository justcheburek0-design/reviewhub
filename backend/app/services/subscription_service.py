"""Subscription and billing service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from app.models.subscription import Plan, Subscription, Invoice, SubscriptionStatus, BillingInterval
from app.models.organization import Organization
from loguru import logger
import stripe

from app.core.config import settings


class SubscriptionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        if settings.STRIPE_SECRET_KEY:
            stripe.api_key = settings.STRIPE_SECRET_KEY

    async def seed_plans(self):
        """Seed default plans."""
        existing = (await self.db.execute(select(Plan))).scalars().all()
        if existing:
            return

        plans = [
            Plan(name="Free", slug="free", description="Perfect for getting started",
                 price_monthly=0, price_yearly=0, max_reviews=50, max_widgets=1,
                 max_members=1, max_sources=1,
                 features={"analytics": False, "integrations": False, "api": False,
                          "custom_branding": false, "priority_support": False},
                 sort_order=0),
            Plan(name="Starter", slug="starter", description="For small businesses",
                 price_monthly=19, price_yearly=190, max_reviews=500, max_widgets=3,
                 max_members=3, max_sources=3,
                 features={"analytics": True, "integrations": False, "api": True,
                          "custom_branding": False, "priority_support": False},
                 stripe_price_id_monthly="price_starter_m",
                 stripe_price_id_yearly="price_starter_y",
                 sort_order=1),
            Plan(name="Pro", slug="pro", description="Growing businesses",
                 price_monthly=49, price_yearly=490, max_reviews=2000, max_widgets=10,
                 max_members=10, max_sources=10,
                 features={"analytics": True, "integrations": True, "api": True,
                          "custom_branding": True, "priority_support": False},
                 stripe_price_id_monthly="price_pro_m",
                 stripe_price_id_yearly="price_pro_y",
                 sort_order=2),
            Plan(name="Business", slug="business", description="For larger teams",
                 price_monthly=99, price_yearly=990, max_reviews=10000, max_widgets=999,
                 max_members=999, max_sources=50,
                 features={"analytics": True, "integrations": True, "api": True,
                          "custom_branding": True, "priority_support": True},
                 stripe_price_id_monthly="price_business_m",
                 stripe_price_id_yearly="price_business_y",
                 sort_order=3),
        ]
        for plan in plans:
            self.db.add(plan)
        logger.info("Default plans seeded")

    async def get_plans(self) -> List[Plan]:
        """Get all active plans."""
        result = await self.db.execute(
            select(Plan).where(Plan.is_active == True, Plan.is_public == True)
            .order_by(Plan.sort_order)
        )
        return list(result.scalars().all())

    async def get_subscription(self, org_id: int) -> Optional[Subscription]:
        """Get subscription for organization."""
        result = await self.db.execute(
            select(Subscription).where(Subscription.organization_id == org_id)
            .order_by(Subscription.created_at.desc())
        )
        return result.scalar_one_or_none()

    async def create_subscription(self, org_id: int, plan_id: int,
                                   interval: str = "monthly") -> Subscription:
        """Create a trial subscription."""
        sub = Subscription(
            organization_id=org_id,
            plan_id=plan_id,
            status=SubscriptionStatus.TRIALING,
            interval=interval,
            trial_ends_at=datetime.utcnow() + timedelta(days=14),
        )
        self.db.add(sub)
        return sub

    async def get_invoices(self, org_id: int) -> List[Invoice]:
        """Get invoices for organization."""
        result = await self.db.execute(
            select(Invoice).where(Invoice.organization_id == org_id)
            .order_by(Invoice.created_at.desc())
        )
        return list(result.scalars().all())

    async def check_limits(self, org_id: int) -> Dict[str, Any]:
        """Check if organization has reached plan limits."""
        sub = await self.get_subscription(org_id)
        if not sub or not sub.plan:
            return {"has_subscription": False, "can_add_reviews": False,
                    "can_add_widgets": False}

        return {
            "has_subscription": True,
            "plan": sub.plan.name,
            "status": sub.status.value,
            "can_add_reviews": True,
            "can_add_widgets": True,
            "max_reviews": sub.plan.max_reviews,
            "max_widgets": sub.plan.max_widgets,
            "max_members": sub.plan.max_members,
            "max_sources": sub.plan.max_sources,
            "trial_ends_at": sub.trial_ends_at.isoformat() if sub.trial_ends_at else None,
        }
