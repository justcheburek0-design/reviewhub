"""Widgets API routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.widget import (
    WidgetCreate, WidgetResponse, WidgetUpdate,
    WidgetSettingsUpdate, WidgetSettingsResponse, WidgetPublicResponse,
)
from app.core.dependencies import get_current_active_user
from loguru import logger

router = APIRouter()


def get_widget_service(db: AsyncSession = Depends(get_db)):
    from app.services.widget_service import WidgetService
    return WidgetService(db)


def get_org_id(current_user: dict = Depends(get_current_active_user)) -> int:
    return current_user.get("organization_id", 1)


@router.get("/", response_model=list[WidgetResponse])
async def list_widgets(
    org_id: int = Depends(get_org_id),
    service=Depends(get_widget_service),
):
    """List all widgets."""
    widgets = await service.list_widgets(org_id)
    return [WidgetResponse.model_validate(w) for w in widgets]


@router.post("/", response_model=WidgetResponse, status_code=201)
async def create_widget(
    data: WidgetCreate,
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(get_current_active_user),
    service=Depends(get_widget_service),
):
    """Create a new widget."""
    widget = await service.create_widget(org_id, current_user["id"], data)
    return WidgetResponse.model_validate(widget)


@router.get("/{widget_id}", response_model=WidgetResponse)
async def get_widget(
    widget_id: int,
    org_id: int = Depends(get_org_id),
    service=Depends(get_widget_service),
):
    """Get widget by ID."""
    widget = await service.get_widget(widget_id, org_id)
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")
    return WidgetResponse.model_validate(widget)


@router.patch("/{widget_id}", response_model=WidgetResponse)
async def update_widget(
    widget_id: int,
    data: WidgetUpdate,
    org_id: int = Depends(get_org_id),
    service=Depends(get_widget_service),
):
    """Update widget."""
    widget = await service.update_widget(widget_id, org_id, **data.model_dump(exclude_unset=True))
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")
    return WidgetResponse.model_validate(widget)


@router.delete("/{widget_id}")
async def delete_widget(
    widget_id: int,
    org_id: int = Depends(get_org_id),
    service=Depends(get_widget_service),
):
    """Delete widget."""
    success = await service.delete_widget(widget_id, org_id)
    if not success:
        raise HTTPException(status_code=404, detail="Widget not found")
    return {"message": "Widget deleted successfully"}


@router.get("/{widget_id}/settings", response_model=WidgetSettingsResponse)
async def get_widget_settings(
    widget_id: int,
    org_id: int = Depends(get_org_id),
    service=Depends(get_widget_service),
):
    """Get widget settings."""
    widget = await service.get_widget(widget_id, org_id)
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")
    if not widget.settings:
        raise HTTPException(status_code=404, detail="Widget settings not found")
    return WidgetSettingsResponse.model_validate(widget.settings)


@router.patch("/{widget_id}/settings", response_model=WidgetSettingsResponse)
async def update_widget_settings(
    widget_id: int,
    data: WidgetSettingsUpdate,
    org_id: int = Depends(get_org_id),
    service=Depends(get_widget_service),
):
    """Update widget settings."""
    settings = await service.update_settings(widget_id, org_id, data)
    if not settings:
        raise HTTPException(status_code=404, detail="Widget not found")
    return WidgetSettingsResponse.model_validate(settings)


@router.post("/{widget_id}/regenerate-key")
async def regenerate_widget_key(
    widget_id: int,
    org_id: int = Depends(get_org_id),
    service=Depends(get_widget_service),
):
    """Regenerate widget API key."""
    new_key = await service.regenerate_api_key(widget_id, org_id)
    if not new_key:
        raise HTTPException(status_code=404, detail="Widget not found")
    return {"api_key": new_key, "message": "API key regenerated. Update your widget embed code."}


# Public endpoint (no auth required)
@router.get("/public/{api_key}", response_model=WidgetPublicResponse, include_in_schema=False)
async def get_public_widget(
    api_key: str,
    service=Depends(get_widget_service),
):
    """Get public widget data (no auth required)."""
    data = await service.get_public_data(api_key)
    if not data:
        raise HTTPException(status_code=404, detail="Widget not found")
    return WidgetPublicResponse(**data)
