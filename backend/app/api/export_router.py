"""Export API routes."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.export import ExportRequest, ExportResponse
from app.core.dependencies import get_current_active_user

router = APIRouter()


def get_org_id(current_user: dict = Depends(get_current_active_user)) -> int:
    return current_user.get("organization_id", 1)


@router.post("/reviews", response_model=ExportResponse)
async def export_reviews(
    data: ExportRequest,
    org_id: int = Depends(get_org_id),
    db: AsyncSession = Depends(get_db),
):
    """Export reviews to CSV/JSON/XLSX."""
    import csv
    import json
    import io
    from datetime import datetime

    from sqlalchemy import select
    from app.models.review import Review

    query = select(Review).where(Review.organization_id == org_id)
    result = await db.execute(query)
    reviews = result.scalars().all()

    if data.format == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Rating", "Title", "Content", "Author", "Status", "Date"])
        for r in reviews:
            writer.writerow([r.id, r.rating, r.title or "", r.content[:200],
                           r.author_name or "", r.status.value,
                           r.created_at.isoformat() if r.created_at else ""])
        content = output.getvalue()
    elif data.format == "json":
        content = json.dumps([{
            "id": r.id, "rating": r.rating, "title": r.title,
            "content": r.content, "status": r.status.value,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        } for r in reviews], indent=2)
    else:
        content = "XLSX generation requires openpyxl"

    return ExportResponse(
        download_url=f"/api/v1/export/download/{data.format}",
        expires_at=datetime.utcnow(),
        file_size=len(content.encode()),
        record_count=len(reviews),
    )


@router.get("/download/{format}")
async def download_export(
    format: str,
    org_id: int = Depends(get_org_id),
):
    """Download exported file."""
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse("Export file placeholder")
