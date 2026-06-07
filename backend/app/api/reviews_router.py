"""Reviews API routes."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List

from app.db.session import get_db
from app.schemas.review import (
    ReviewCreate, ReviewResponse, ReviewUpdate, ReviewList,
    ReviewFilter, ReviewReplyCreate, ReviewReplyResponse, ReviewStats,
    ReviewImport,
)
from app.core.dependencies import get_current_active_user, require_premium
from app.models.review import ReviewStatus
from loguru import logger

router = APIRouter()


def get_review_service(db: AsyncSession = Depends(get_db)):
    from app.services.review_service import ReviewService
    return ReviewService(db)


def get_org_id(current_user: dict = Depends(get_current_active_user)) -> int:
    """Extract organization ID from user context."""
    return current_user.get("organization_id", 1)


@router.get("/", response_model=ReviewList)
async def list_reviews(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    sentiment: Optional[str] = None,
    source: Optional[str] = None,
    min_rating: Optional[float] = None,
    max_rating: Optional[float] = None,
    is_featured: Optional[bool] = None,
    search: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    org_id: int = Depends(get_org_id),
    service=Depends(get_review_service),
):
    """List reviews with filtering and pagination."""
    filters = ReviewFilter(
        status=status, sentiment=sentiment, source=source,
        min_rating=min_rating, max_rating=max_rating,
        is_featured=is_featured, search=search,
        sort_by=sort_by, sort_order=sort_order,
    )
    reviews, total = await service.list_reviews(org_id, filters, page, per_page)
    total_pages = (total + per_page - 1) // per_page
    return ReviewList(
        items=[ReviewResponse.model_validate(r) for r in reviews],
        total=total, page=page, per_page=per_page, total_pages=total_pages,
    )


@router.post("/", response_model=ReviewResponse, status_code=201)
async def create_review(
    data: ReviewCreate,
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(get_current_active_user),
    service=Depends(get_review_service),
):
    """Create a new review (via API)."""
    review = await service.create_review(
        org_id, data, source="api", user_id=current_user.get("id"),
    )
    return ReviewResponse.model_validate(review)


@router.get("/stats", response_model=ReviewStats)
async def get_review_stats(
    org_id: int = Depends(get_org_id),
    service=Depends(get_review_service),
):
    """Get review statistics."""
    stats = await service.get_stats(org_id)
    return ReviewStats(**stats)


@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(
    review_id: int,
    org_id: int = Depends(get_org_id),
    service=Depends(get_review_service),
):
    """Get a single review."""
    review = await service.get_review(review_id, org_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return ReviewResponse.model_validate(review)


@router.patch("/{review_id}", response_model=ReviewResponse)
async def update_review(
    review_id: int,
    data: ReviewUpdate,
    org_id: int = Depends(get_org_id),
    service=Depends(get_review_service),
):
    """Update a review."""
    review = await service.update_review(review_id, org_id, data)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return ReviewResponse.model_validate(review)


@router.delete("/{review_id}")
async def delete_review(
    review_id: int,
    org_id: int = Depends(get_org_id),
    service=Depends(get_review_service),
):
    """Delete a review."""
    success = await service.delete_review(review_id, org_id)
    if not success:
        raise HTTPException(status_code=404, detail="Review not found")
    return {"message": "Review deleted successfully"}


@router.post("/{review_id}/reply", response_model=ReviewReplyResponse)
async def reply_to_review(
    review_id: int,
    data: ReviewReplyCreate,
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(get_current_active_user),
    service=Depends(get_review_service),
):
    """Reply to a review."""
    review = await service.get_review(review_id, org_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    reply = await service.add_reply(review_id, current_user["id"], data.content, data.is_internal)
    return ReviewReplyResponse.model_validate(reply)


@router.post("/bulk/approve")
async def bulk_approve(
    review_ids: List[int],
    org_id: int = Depends(get_org_id),
    service=Depends(get_review_service),
):
    """Bulk approve reviews."""
    count = await service.bulk_approve(review_ids, org_id)
    return {"message": f"{count} reviews approved"}


@router.post("/bulk/delete")
async def bulk_delete(
    review_ids: List[int],
    org_id: int = Depends(get_org_id),
    service=Depends(get_review_service),
):
    """Bulk delete reviews."""
    count = await service.bulk_delete(review_ids, org_id)
    return {"message": f"{count} reviews deleted"}


@router.post("/import")
async def import_reviews(
    data: ReviewImport,
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(require_premium),
    service=Depends(get_review_service),
):
    """Import reviews from external source (premium feature)."""
    created = []
    for review_data in data.reviews:
        review = await service.create_review(org_id, review_data, source=data.source)
        created.append(review.id)
    return {"message": f"Imported {len(created)} reviews", "review_ids": created}
