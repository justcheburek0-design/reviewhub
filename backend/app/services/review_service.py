"""Review CRUD and management service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, desc, asc
from typing import Optional, List, Tuple, Dict, Any
from app.models.review import Review, ReviewReply, ReviewTag, ReviewStatus
from app.schemas.review import ReviewCreate, ReviewUpdate, ReviewFilter
from app.core.events import emit_event
from loguru import logger


class ReviewService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_review(self, org_id: int, data: ReviewCreate,
                            source: str = "widget",
                            user_id: Optional[int] = None) -> Review:
        """Create a new review."""
        review = Review(
            organization_id=org_id,
            user_id=user_id,
            source=source,
            rating=data.rating,
            title=data.title,
            content=data.content,
            author_name=data.author_name,
            author_email=data.author_email,
            is_anonymous=data.is_anonymous,
            status=ReviewStatus.PENDING,
            metadata_json=str(data.metadata) if data.metadata else None,
        )
        self.db.add(review)
        await self.db.flush()

        for tag_name in data.tags:
            tag = ReviewTag(review_id=review.id, tag=tag_name)
            self.db.add(tag)

        await emit_event("review.submitted", {
            "review_id": review.id, "org_id": org_id, "rating": data.rating,
        })
        logger.info(f"Review created: id={review.id}, org={org_id}")
        return review

    async def get_review(self, review_id: int, org_id: int) -> Optional[Review]:
        """Get a single review by ID."""
        result = await self.db.execute(
            select(Review).where(Review.id == review_id, Review.organization_id == org_id)
        )
        return result.scalar_one_or_none()

    async def list_reviews(self, org_id: int, filters: ReviewFilter,
                           page: int = 1, per_page: int = 20) -> Tuple[List[Review], int]:
        """List reviews with filtering and pagination."""
        query = select(Review).where(Review.organization_id == org_id)

        if filters.status:
            query = query.where(Review.status == filters.status)
        if filters.sentiment:
            query = query.where(Review.sentiment == filters.sentiment)
        if filters.source:
            query = query.where(Review.source == filters.source)
        if filters.min_rating:
            query = query.where(Review.rating >= filters.min_rating)
        if filters.max_rating:
            query = query.where(Review.rating <= filters.max_rating)
        if filters.is_featured is not None:
            query = query.where(Review.is_featured == filters.is_featured)
        if filters.search:
            term = f"%{filters.search}%"
            query = query.where(
                or_(
                    Review.content.ilike(term),
                    Review.title.ilike(term),
                    Review.author_name.ilike(term),
                )
            )

        count_query = select(func.count()).select_from(query.subquery())
        total = (await self.db.execute(count_query)).scalar_one()

        sort_col = getattr(Review, filters.sort_by, Review.created_at)
        order_fn = desc if filters.sort_order == "desc" else asc
        query = query.order_by(order_fn(sort_col)).offset((page - 1) * per_page).limit(per_page)
        result = await self.db.execute(query)
        return list(result.scalars().all()), total

    async def update_review(self, review_id: int, org_id: int, data: ReviewUpdate) -> Optional[Review]:
        """Update a review."""
        review = await self.get_review(review_id, org_id)
        if not review:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if field != "tags":
                setattr(review, field, value)
        if data.tags is not None:
            existing = await self.db.execute(select(ReviewTag).where(ReviewTag.review_id == review_id))
            for t in existing.scalars().all():
                await self.db.delete(t)
            for tag_name in data.tags:
                self.db.add(ReviewTag(review_id=review.id, tag=tag_name))
        return review

    async def delete_review(self, review_id: int, org_id: int) -> bool:
        """Delete a review."""
        review = await self.get_review(review_id, org_id)
        if not review:
            return False
        await self.db.delete(review)
        logger.info(f"Review deleted: id={review_id}")
        return True

    async def add_reply(self, review_id: int, user_id: int, content: str,
                        is_internal: bool = False) -> ReviewReply:
        """Add a reply to a review."""
        reply = ReviewReply(
            review_id=review_id, user_id=user_id,
            content=content, is_internal=is_internal,
        )
        self.db.add(reply)
        await self.db.flush()
        await emit_event("review.replied", {"review_id": review_id, "user_id": user_id})
        return reply

    async def get_stats(self, org_id: int) -> Dict[str, Any]:
        """Get review statistics."""
        from sqlalchemy import case
        row = (await self.db.execute(
            select(
                func.count(Review.id).label("total"),
                func.avg(Review.rating).label("avg_rating"),
                func.sum(case((Review.rating == 5, 1), else_=0)).label("five"),
                func.sum(case((Review.rating == 4, 1), else_=0)).label("four"),
                func.sum(case((Review.rating == 3, 1), else_=0)).label("three"),
                func.sum(case((Review.rating == 2, 1), else_=0)).label("two"),
                func.sum(case((Review.rating == 1, 1), else_=0)).label("one"),
            ).where(Review.organization_id == org_id, Review.status == ReviewStatus.APPROVED)
        )).first()

        total = row.total or 0
        return {
            "total": total,
            "avg_rating": round(float(row.avg_rating or 0), 2),
            "five_star": row.five or 0,
            "four_star": row.four or 0,
            "three_star": row.three or 0,
            "two_star": row.two or 0,
            "one_star": row.one or 0,
        }

    async def bulk_approve(self, review_ids: List[int], org_id: int) -> int:
        """Bulk approve reviews."""
        from sqlalchemy import update
        result = await self.db.execute(
            update(Review)
            .where(Review.id.in_(review_ids), Review.organization_id == org_id)
            .values(status=ReviewStatus.APPROVED)
        )
        return result.rowcount

    async def bulk_delete(self, review_ids: List[int], org_id: int) -> int:
        """Bulk delete reviews."""
        from sqlalchemy import delete
        result = await self.db.execute(
            delete(Review).where(Review.id.in_(review_ids), Review.organization_id == org_id)
        )
        return result.rowcount
