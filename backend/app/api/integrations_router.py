"""Integrations API routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.integration import (
    IntegrationCreate, IntegrationUpdate, IntegrationResponse,
    IntegrationTestRequest, WebhookLogResponse,
)
from app.core.dependencies import get_current_active_user, require_premium

router = APIRouter()


def get_integration_service(db: AsyncSession = Depends(get_db)):
    from app.services.integration_service import IntegrationService
    return IntegrationService(db)


def get_org_id(current_user: dict = Depends(get_current_active_user)) -> int:
    return current_user.get("organization_id", 1)


@router.get("/", response_model=list[IntegrationResponse])
async def list_integrations(
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(require_premium),
    service=Depends(get_integration_service),
):
    """List all integrations (premium)."""
    integrations = await service.list_integrations(org_id)
    return [IntegrationResponse.model_validate(i) for i in integrations]


@router.post("/", response_model=IntegrationResponse, status_code=201)
async def create_integration(
    data: IntegrationCreate,
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(require_premium),
    service=Depends(get_integration_service),
):
    """Create a new integration (premium)."""
    integration = await service.create_integration(org_id, data)
    return IntegrationResponse.model_validate(integration)


@router.get("/{integration_id}", response_model=IntegrationResponse)
async def get_integration(
    integration_id: int,
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(require_premium),
    service=Depends(get_integration_service),
):
    """Get integration by ID."""
    integration = await service.get_integration(integration_id, org_id)
    if not integration:
        raise HTTPException(status_code=404, detail="Integration not found")
    return IntegrationResponse.model_validate(integration)


@router.patch("/{integration_id}", response_model=IntegrationResponse)
async def update_integration(
    integration_id: int,
    data: IntegrationUpdate,
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(require_premium),
    service=Depends(get_integration_service),
):
    """Update integration."""
    integration = await service.update_integration(integration_id, org_id, data)
    if not integration:
        raise HTTPException(status_code=404, detail="Integration not found")
    return IntegrationResponse.model_validate(integration)


@router.delete("/{integration_id}")
async def delete_integration(
    integration_id: int,
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(require_premium),
    service=Depends(get_integration_service),
):
    """Delete integration."""
    success = await service.delete_integration(integration_id, org_id)
    if not success:
        raise HTTPException(status_code=404, detail="Integration not found")
    return {"message": "Integration deleted"}


@router.post("/{integration_id}/test")
async def test_integration(
    integration_id: int,
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(require_premium),
    service=Depends(get_integration_service),
):
    """Test integration."""
    success = await service.trigger_integration(
        integration_id, "test", {"message": "Test from ReviewHub"}
    )
    return {"success": success, "message": "Test triggered"}


@router.get("/{integration_id}/logs", response_model=list[WebhookLogResponse])
async def get_integration_logs(
    integration_id: int,
    limit: int = 50,
    org_id: int = Depends(get_org_id),
    current_user: dict = Depends(require_premium),
    service=Depends(get_integration_service),
):
    """Get integration webhook logs."""
    logs = await service.get_webhook_logs(integration_id, limit)
    return [WebhookLogResponse.model_validate(log) for log in logs]
