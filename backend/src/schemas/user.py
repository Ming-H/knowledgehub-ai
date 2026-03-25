"""
User-related Pydantic schemas.
"""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from src.schemas.common import BaseSchema, TimestampMixin


# Base user schema
class UserBase(BaseSchema):
    """Base user schema with common fields."""

    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    full_name: Optional[str] = Field(None, max_length=255)


class UserCreate(UserBase):
    """Schema for creating a new user."""

    password: str = Field(..., min_length=8, max_length=100)
    tenant_id: Optional[UUID] = None
    role: str = Field(default="viewer", pattern="^(admin|editor|viewer)$")


class UserUpdate(BaseSchema):
    """Schema for updating a user."""

    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    full_name: Optional[str] = Field(None, max_length=255)
    avatar_url: Optional[str] = Field(None, max_length=500)
    preferences: Optional[dict] = None


class UserPasswordUpdate(BaseSchema):
    """Schema for updating user password."""

    current_password: str = Field(..., min_length=8)
    new_password: str = Field(..., min_length=8, max_length=100)


class UserResponse(UserBase, TimestampMixin):
    """Schema for user response."""

    id: UUID
    tenant_id: UUID
    role: str
    avatar_url: Optional[str]
    is_active: bool
    is_verified: bool
    preferences: dict


class UserBrief(BaseSchema):
    """Brief user info for nested responses."""

    id: UUID
    email: str
    username: str
    full_name: Optional[str]
    avatar_url: Optional[str]


# Authentication schemas
class LoginRequest(BaseSchema):
    """Schema for login request."""

    email: EmailStr
    password: str = Field(..., min_length=1)


class LoginResponse(BaseSchema):
    """Schema for login response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class TokenRefresh(BaseSchema):
    """Schema for token refresh."""

    refresh_token: str


class TokenResponse(BaseSchema):
    """Schema for token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class PasswordResetRequest(BaseSchema):
    """Schema for password reset request."""

    email: EmailStr


class PasswordResetConfirm(BaseSchema):
    """Schema for password reset confirmation."""

    token: str
    new_password: str = Field(..., min_length=8, max_length=100)


# User list with pagination
class UserListResponse(BaseSchema):
    """Schema for user list response."""

    items: List[UserResponse]
    total: int
    page: int
    page_size: int
