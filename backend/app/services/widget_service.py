"""Widget management service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List, Dict, Any
import secrets
from app.models.widget import Widget, WidgetSettings
from app.schemas.widget import WidgetCreate, WidgetSettingsUpdate
from loguru import logger


class WidgetService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_widget(self, org_id: int, user_id: int, data: WidgetCreate) -> Widget:
        """Create a new review widget."""
        api_key = f"widget_{secrets.token_urlsafe(24)}"
        widget = Widget(
            organization_id=org_id,
            user_id=user_id,
            name=data.name,
            widget_type=data.widget_type,
            api_key=api_key,
            is_active=True,
        )
        self.db.add(widget)
        await self.db.flush()

        # Create default settings
        settings = WidgetSettings(widget_id=widget.id)
        self.db.add(settings)

        logger.info(f"Widget created: {widget.id} for org {org_id}")
        return widget

    async def get_widget(self, widget_id: int, org_id: int) -> Optional[Widget]:
        """Get widget by ID."""
        result = await self.db.execute(
            select(Widget).where(Widget.id == widget_id, Widget.organization_id == org_id)
        )
        return result.scalar_one_or_none()

    async def get_widget_by_api_key(self, api_key: str) -> Optional[Widget]:
        """Get widget by public API key."""
        result = await self.db.execute(
            select(Widget).where(Widget.api_key == api_key, Widget.is_active == True)
        )
        return result.scalar_one_or_none()

    async def list_widgets(self, org_id: int) -> List[Widget]:
        """List all widgets for organization."""
        result = await self.db.execute(
            select(Widget).where(Widget.organization_id == org_id)
        )
        return list(result.scalars().all())

    async def update_widget(self, widget_id: int, org_id: int, **kwargs) -> Optional[Widget]:
        """Update widget."""
        widget = await self.get_widget(widget_id, org_id)
        if not widget:
            return None
        for field, value in kwargs.items():
            if hasattr(widget, field) and value is not None:
                setattr(widget, field, value)
        return widget

    async def delete_widget(self, widget_id: int, org_id: int) -> bool:
        """Delete widget."""
        widget = await self.get_widget(widget_id, org_id)
        if not widget:
            return False
        await self.db.delete(widget)
        return True

    async def update_settings(self, widget_id: int, org_id: int,
                              data: WidgetSettingsUpdate) -> Optional[WidgetSettings]:
        """Update widget settings."""
        widget = await self.get_widget(widget_id, org_id)
        if not widget:
            return None

        result = await self.db.execute(
            select(WidgetSettings).where(WidgetSettings.widget_id == widget_id)
        )
        settings = result.scalar_one_or_none()
        if not settings:
            settings = WidgetSettings(widget_id=widget_id)
            self.db.add(settings)

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if hasattr(settings, field) and value is not None:
                setattr(settings, field, value)

        return settings

    async def get_public_data(self, api_key: str) -> Optional[Dict[str, Any]]:
        """Get public widget data with reviews."""
        widget = await self.get_widget_by_api_key(api_key)
        if not widget:
            return None
        return {
            "widget": {
                "id": widget.id,
                "name": widget.name,
                "widget_type": widget.widget_type,
            },
            "settings": widget.settings.__dict__ if widget.settings else {},
        }

    async def regenerate_api_key(self, widget_id: int, org_id: int) -> Optional[str]:
        """Regenerate widget API key."""
        widget = await self.get_widget(widget_id, org_id)
        if not widget:
            return None
        new_key = f"widget_{secrets.token_urlsafe(24)}"
        widget.api_key = new_key
        return new_key
