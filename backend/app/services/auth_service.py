"""Authentication service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from app.models.user import User, Organization, OrganizationMember, UserRole
from app.schemas.user import UserCreate, TokenResponse
from app.core.security import (
    hash_password, verify_password, create_access_token,
    create_refresh_token, generate_api_key, generate_api_secret, hash_api_key
)
from app.core.events import emit_event
from loguru import logger
import secrets


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, data: UserCreate) -> TokenResponse:
        """Register a new user with organization."""
        existing = await self.db.execute(select(User).where(User.email == data.email))
        if existing.scalar_one_or_none():
            raise ValueError("Email already registered")

        user = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
            role=UserRole.OWNER,
            verification_token=secrets.token_urlsafe(32),
        )
        self.db.add(user)
        await self.db.flush()

        org = Organization(
            name=f"{data.full_name or data.email.split('@')[0]}'s Organization",
            slug=f"org-{user.id}-{secrets.token_hex(4)}",
        )
        self.db.add(org)
        await self.db.flush()

        member = OrganizationMember(
            user_id=user.id,
            organization_id=org.id,
            role=UserRole.OWNER,
        )
        self.db.add(member)

        access_token = create_access_token({
            "user_id": user.id, "email": user.email, "role": "owner",
            "plan": user.plan.value, "is_active": user.is_active,
        })
        refresh_token = create_refresh_token({"user_id": user.id})

        await emit_event("user.registered", {"user_id": user.id, "email": data.email})
        logger.info(f"User registered: {data.email}")

        return TokenResponse(access_token=access_token, refresh_token=refresh_token)

    async def login(self, email: str, password: str) -> TokenResponse:
        """Authenticate user and return tokens."""
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.hashed_password):
            raise ValueError("Invalid email or password")
        if not user.is_active:
            raise ValueError("Account is disabled")

        user.login_count = (user.login_count or 0) + 1

        access_token = create_access_token({
            "user_id": user.id, "email": user.email,
            "role": user.role.value, "plan": user.plan.value,
            "is_active": user.is_active,
        })
        refresh_token = create_refresh_token({"user_id": user.id})

        return TokenResponse(access_token=access_token, refresh_token=refresh_token)

    async def refresh_token(self, token: str) -> TokenResponse:
        """Refresh access token using refresh token."""
        from app.core.security import decode_token
        payload = decode_token(token)
        if not payload or payload.get("type") != "refresh":
            raise ValueError("Invalid refresh token")

        user_id = payload.get("user_id")
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user or not user.is_active:
            raise ValueError("User not found or inactive")

        access_token = create_access_token({
            "user_id": user.id, "email": user.email,
            "role": user.role.value, "plan": user.plan.value,
            "is_active": user.is_active,
        })
        new_refresh = create_refresh_token({"user_id": user.id})

        return TokenResponse(access_token=access_token, refresh_token=new_refresh)

    async def get_profile(self, user_id: int) -> Optional[dict]:
        """Get user profile with organizations."""
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            return None

        org_result = await self.db.execute(
            select(OrganizationMember).where(OrganizationMember.user_id == user.id)
        )
        memberships = org_result.scalars().all()

        return {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
            "plan": user.plan.value,
            "is_active": user.is_active,
            "is_verified": user.is_verified,
            "avatar_url": user.avatar_url,
            "timezone": user.timezone,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "organizations": [
                {"id": m.organization_id, "role": m.role.value,
                 "joined_at": m.joined_at.isoformat() if m.joined_at else None}
                for m in memberships
            ],
        }

    async def generate_api_keys(self, user_id: int) -> dict:
        """Generate API keys for user."""
        api_key = generate_api_key()
        api_secret = generate_api_secret()

        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("User not found")

        user.api_key = api_key
        user.api_secret_hash = hash_api_key(api_secret)
        return {"api_key": api_key, "api_secret": api_secret}

    async def forgot_password(self, email: str) -> str:
        """Generate password reset token."""
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user:
            from datetime import datetime, timedelta
            user.reset_token = secrets.token_urlsafe(32)
            user.reset_token_expires = datetime.utcnow() + timedelta(hours=24)
        return "If the email exists, a reset link has been sent"

    async def reset_password(self, token: str, new_password: str) -> bool:
        """Reset password using token."""
        from datetime import datetime
        result = await self.db.execute(select(User).where(User.reset_token == token))
        user = result.scalar_one_or_none()
        if not user or not user.reset_token_expires:
            raise ValueError("Invalid reset token")
        if user.reset_token_expires < datetime.utcnow():
            raise ValueError("Reset token expired")
        user.hashed_password = hash_password(new_password)
        user.reset_token = None
        user.reset_token_expires = None
        return True
