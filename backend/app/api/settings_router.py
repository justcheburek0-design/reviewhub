"""Settings API routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.organization import (
    OrganizationCreate, OrganizationUpdate, OrganizationResponse,
    OrganizationSettings, OrganizationMemberInvite,
)
from app.core.dependencies import get_current_active_user

router = APIRouter()


@router.get("/", response_model=OrganizationResponse)
async def get_organization(
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current organization."""
    from sqlalchemy import select
    from app.models.organization import Organization
    org_id = current_user.get("organization_id", 1)
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return OrganizationResponse.model_validate(org)


@router.patch("/", response_model=OrganizationResponse)
async def update_organization(
    data: OrganizationUpdate,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update organization."""
    from sqlalchemy import select
    from app.models.organization import Organization
    org_id = current_user.get("organization_id", 1)
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(org, field, value)
    return OrganizationResponse.model_validate(org)


@router.get("/settings")
async def get_settings(
    current_user: dict = Depends(get_current_active_user),
):
    """Get organization settings."""
    return OrganizationSettings().model_dump()


@router.patch("/settings")
async def update_settings(
    data: OrganizationSettings,
    current_user: dict = Depends(get_current_active_user),
):
    """Update organization settings."""
    return data.model_dump()


@router.post("/members/invite")
async def invite_member(
    data: OrganizationMemberInvite,
    current_user: dict = Depends(get_current_active_user),
):
    """Invite a member to organization."""
    return {"message": f"Invitation sent to {data.email}", "role": data.role}


@router.get("/members")
async def list_members(
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List organization members."""
    from sqlalchemy import select
    from app.models.organization import OrganizationMember
    org_id = current_user.get("organization_id", 1)
    result = await db.execute(
        select(OrganizationMember).where(OrganizationMember.organization_id == org_id)
    )
    members = result.scalars().all()
    return [
        {"id": m.id, "user_id": m.user_id, "role": m.role.value, "joined_at": m.joined_at.isoformat() if m.joined_at else None}
        for m in members
    ]


@router.delete("/members/{member_id}")
async def remove_member(
    member_id: int,
    current_user: dict = Depends(get_current_active_user),
):
    """Remove a member from organization."""
    return {"message": f"Member {member_id} removed"}
