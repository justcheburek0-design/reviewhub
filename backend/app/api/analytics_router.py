"""Analytics API routes."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.analytics import AnalyticsResponse
from app.core.dependencies import get_current_active_user, require_premium

router = APIRouter()


def get_analytics_service(db: AsyncSession = Depends(get_db)):
    from app.services.analytics_service import AnalyticsService
    return AnalyticsService(db)


def get_org_id(current_user: dict = Depends(get_current_active_user)) -> int:
    return current_user.get("organization_id", 1)


@router.get("/", response_model=AnalyticsResponse)
async def get_analytics(
    date_from: str = Query(..., description="Start date (YYYY-MM-DD)"),
    date_to: str = Query(..., description="End date (YYYY-MM-DD)"),
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(require_premium),
    service=Depends(get_analytics_service),
):
    """Get detailed analytics (premium feature)."""
    return service.get_detailed_analytics(org_id, date_from, date_to)


@router.get("/export")
async def export_analytics(
    date_from: str = Query(...),
    date_to: str = Query(...),
    format: str = Query("csv", regex="^(csv|json|xlsx)$"),
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(require_premium),
):
    """Export analytics data (premium feature)."""
    return {
        "download_url": f"/api/v1/export/analytics?from={date_from}&to={date_to}&format={format}",
        "format": format,
        "record_count": 0,
    }
