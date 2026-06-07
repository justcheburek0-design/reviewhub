"""User Pydantic schemas."""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    avatar_url: Optional[str] = None
    timezone: Optional[str] = "UTC"
    locale: Optional[str] = "en"

class UserResponse(UserBase):
    id: int
    role: str
    plan: str
    is_active: bool
    is_verified: bool
    avatar_url: Optional[str] = None
    timezone: str = "UTC"
    created_at: datetime

    class Config:
        from_attributes = True

class UserProfileResponse(UserResponse):
    organizations: List[dict] = []
    login_count: int = 0
    last_login: Optional[datetime] = None

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 1800

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8, max_length=128)

class APIKeyResponse(BaseModel):
    api_key: str
    api_secret: str
    message: str = "Store the secret securely - it will not be shown again"

class PaginatedUserResponse(BaseModel):
    items: List[UserResponse]
    total: int
    page: int
    per_page: int
    total_pages: int
