"""Analytics service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from app.models.review import Review, ReviewStatus
from app.models.analytics import AnalyticsSnapshot, SentimentCache
from loguru import logger


class AnalyticsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_dashboard_stats(self, org_id: int) -> Dict[str, Any]:
        """Get dashboard statistics."""
        now = datetime.utcnow()
        thirty_days_ago = now - timedelta(days=30)

        # Total reviews
        total = (await self.db.execute(
            select(func.count(Review.id))
            .where(Review.organization_id == org_id, Review.status == ReviewStatus.APPROVED)
        )).scalar_one()

        # Average rating
        avg = (await self.db.execute(
            select(func.avg(Review.rating))
            .where(Review.organization_id == org_id, Review.status == ReviewStatus.APPROVED)
        )).scalar_one()

        # Rating distribution
        from sqlalchemy import case
        row = (await self.db.execute(
            select(
                func.sum(case((Review.rating == 5, 1), else_=0)).label("five"),
                func.sum(case((Review.rating == 4, 1), else_=0)).label("four"),
                func.sum(case((Review.rating == 3, 1), else_=0)).label("three"),
                func.sum(case((Review.rating == 2, 1), else_=0)).label("two"),
                func.sum(case((Review.rating == 1, 1), else_=0)).label("one"),
            ).where(Review.organization_id == org_id, Review.status == ReviewStatus.APPROVED)
        )).first()

        # Sentiment breakdown
        sentiments = (await self.db.execute(
            select(Review.sentiment, func.count(Review.id))
            .where(
                Review.organization_id == org_id,
                Review.status == ReviewStatus.APPROVED,
                Review.sentiment.isnot(None),
            )
            .group_by(Review.sentiment)
        )).all()

        sentiment_map = {s: c for s, c in sentiments}

        # Recent reviews
        recent = (await self.db.execute(
            select(Review)
            .where(Review.organization_id == org_id)
            .order_by(Review.created_at.desc())
            .limit(5)
        )).scalars().all()

        # This month vs last month
        this_month = (await self.db.execute(
            select(func.count(Review.id))
            .where(
                Review.organization_id == org_id,
                Review.created_at >= thirty_days_ago,
                Review.status == ReviewStatus.APPROVED,
            )
        )).scalar_one()

        return {
            "total_reviews": total or 0,
            "avg_rating": round(float(avg or 0), 2),
            "response_rate": 0,
            "sentiment_breakdown": sentiment_map,
            "recent_reviews": [{"id": r.id, "content": r.content[:100], "rating": r.rating,
                                "status": r.status.value, "created_at": r.created_at.isoformat() if r.created_at else None}
                               for r in recent],
            "rating_distribution": {
                "5": row.five or 0, "4": row.four or 0,
                "3": row.three or 0, "2": row.two or 0, "1": row.one or 0,
            },
            "this_month_reviews": this_month or 0,
            "top_tags": [],
            "response_time_avg": 0,
            "nps_score": 0,
        }

    def get_detailed_analytics(self, org_id: int, date_from: str, date_to: str) -> Dict[str, Any]:
        """Get detailed analytics for date range."""
        return {
            "date_from": date_from,
            "date_to": date_to,
            "total_reviews": 0,
            "avg_rating": 0,
            "rating_distribution": {},
            "sentiment_breakdown": {},
            "source_breakdown": {},
            "daily_trends": [],
            "hourly_distribution": [],
            "top_keywords": [],
            "nps_score": 0,
        }

    async def calculate_nps(self, org_id: int) -> Dict[str, Any]:
        """Calculate Net Promoter Score."""
        from sqlalchemy import case
        row = (await self.db.execute(
            select(
                func.sum(case((Review.rating >= 4, 1), else_=0)).label("promoters"),
                func.sum(case((Review.rating == 3, 1), else_=0)).label("passives"),
                func.sum(case((Review.rating <= 2, 1), else_=0)).label("detractors"),
                func.count(Review.id).label("total"),
            ).where(
                Review.organization_id == org_id,
                Review.status == ReviewStatus.APPROVED,
            )
        )).first()

        total = row.total or 0
        if total == 0:
            return {"score": 0, "promoters": 0, "passives": 0, "detractors": 0,
                    "promoters_pct": 0, "passives_pct": 0, "detractors_pct": 0, "trend": []}

        promoters = row.promoters or 0
        passives = row.passives or 0
        detractors = row.detractors or 0
        score = ((promoters - detractors) / total) * 100

        return {
            "score": round(score, 1),
            "promoters": promoters,
            "passives": passives,
            "detractors": detractors,
            "promoters_pct": round(promoters / total * 100, 1),
            "passives_pct": round(passives / total * 100, 1),
            "detractors_pct": round(detractors / total * 100, 1),
            "trend": [],
        }

    async def get_daily_trends(self, org_id: int, days: int = 30) -> List[Dict[str, Any]]:
        """Get daily review trends."""
        from sqlalchemy import cast, Date
        results = (await self.db.execute(
            select(
                cast(Review.created_at, Date).label("date"),
                func.count(Review.id).label("count"),
                func.avg(Review.rating).label("avg_rating"),
            )
            .where(
                Review.organization_id == org_id,
                Review.created_at >= datetime.utcnow() - timedelta(days=days),
            )
            .group_by(cast(Review.created_at, Date))
            .order_by(cast(Review.created_at, Date))
        )).all()

        return [
            {"date": str(r.date), "reviews": r.count, "avg_rating": round(float(r.avg_rating or 0), 2)}
            for r in results
        ]
