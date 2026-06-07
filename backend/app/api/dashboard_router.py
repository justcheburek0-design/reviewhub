"""Dashboard API routes."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.analytics import DashboardStats
from app.core.dependencies import get_current_active_user

router = APIRouter()


def get_analytics_service(db: AsyncSession = Depends(get_db)):
    from app.services.analytics_service import AnalyticsService
    return AnalyticsService(db)


def get_org_id(current_user: dict = Depends(get_current_active_user)) -> int:
    return current_user.get("organization_id", 1)


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    org_id: int = Depends(get_org_id),
    service=Depends(get_analytics_service),
):
    """Get dashboard statistics."""
    stats = await service.get_dashboard_stats(org_id)
    return DashboardStats(**stats)


@router.get("/trends")
async def get_trends(
    days: int = 30,
    org_id: int = Depends(get_org_id),
    service=Depends(get_analytics_service),
):
    """Get daily trends."""
    trends = await service.get_daily_trends(org_id, days)
    return {"trends": trends, "days": days}


@router.get("/nps")
async def get_nps(
    org_id: int = Depends(get_org_id),
    service=Depends(get_analytics_service),
):
    """Get NPS score."""
    return await service.calculate_nps(org_id)


@router.get("/recent")
async def get_recent_activity(
    org_id: int = Depends(get_org_id),
    service=Depends(get_analytics_service),
):
    """Get recent activity."""
    stats = await service.get_dashboard_stats(org_id)
    return {"recent_reviews": stats.get("recent_reviews", [])}
