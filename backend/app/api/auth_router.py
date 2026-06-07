"""Authentication API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.db.session import get_db
from app.schemas.user import (
    UserCreate, UserResponse, UserUpdate, UserProfileResponse,
    TokenResponse, LoginRequest, RefreshTokenRequest,
    ChangePasswordRequest, ForgotPasswordRequest, ResetPasswordRequest,
    APIKeyResponse,
)
from app.core.dependencies import get_current_user, get_current_active_user
from app.core.security import hash_password
from loguru import logger

router = APIRouter()


def get_auth_service(db: AsyncSession = Depends(get_db)):
    from app.services.auth_service import AuthService
    return AuthService(db)


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(data: UserCreate, service=Depends(get_auth_service)):
    """Register a new user account."""
    try:
        return await service.register(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, service=Depends(get_auth_service)):
    """Login with email and password."""
    try:
        return await service.login(data.email, data.password)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(data: RefreshTokenRequest, service=Depends(get_auth_service)):
    """Refresh access token."""
    try:
        return await service.refresh_token(data.refresh_token)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/me", response_model=dict)
async def get_me(current_user: dict = Depends(get_current_active_user),
                 service=Depends(get_auth_service)):
    """Get current user profile."""
    profile = await service.get_profile(current_user["id"])
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")
    return profile


@router.patch("/me", response_model=dict)
async def update_me(data: UserUpdate, current_user: dict = Depends(get_current_active_user),
                    db: AsyncSession = Depends(get_db)):
    """Update current user profile."""
    from sqlalchemy import select
    from app.models.user import User
    result = await db.execute(select(User).where(User.id == current_user["id"]))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    return await get_me(current_user, get_auth_service(db))


@router.post("/change-password")
async def change_password(data: ChangePasswordRequest,
                          current_user: dict = Depends(get_current_active_user),
                          db: AsyncSession = Depends(get_db)):
    """Change user password."""
    from sqlalchemy import select
    from app.models.user import User
    from app.core.security import verify_password
    result = await db.execute(select(User).where(User.id == current_user["id"]))
    user = result.scalar_one_or_none()
    if not user or not verify_password(data.current_password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    user.hashed_password = hash_password(data.new_password)
    return {"message": "Password changed successfully"}


@router.post("/forgot-password")
async def forgot_password(data: ForgotPasswordRequest,
                          service=Depends(get_auth_service)):
    """Request password reset."""
    message = await service.forgot_password(data.email)
    return {"message": message}


@router.post("/reset-password")
async def reset_password(data: ResetPasswordRequest,
                         service=Depends(get_auth_service)):
    """Reset password using token."""
    try:
        await service.reset_password(data.token, data.new_password)
        return {"message": "Password reset successfully"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/api-keys")
async def generate_api_keys(current_user: dict = Depends(get_current_active_user),
                            service=Depends(get_auth_service)):
    """Generate API keys for current user."""
    keys = await service.generate_api_keys(current_user["id"])
    return keys


@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_active_user)):
    """Logout (client-side token deletion)."""
    return {"message": "Logged out successfully"}
