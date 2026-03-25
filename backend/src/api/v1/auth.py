"""
Authentication API endpoints.
"""

from datetime import timedelta

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import settings
from src.api.deps import get_current_user
from src.core.exceptions import InvalidCredentialsError, NotFoundError
from src.core.security import (
    create_access_token,
    create_refresh_token,
    create_token_pair,
    decode_token,
    verify_password,
)
from src.models import User
from src.models.base import get_db
from src.schemas import (
    LoginRequest,
    LoginResponse,
    TokenRefresh,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> LoginResponse:
    """
    Authenticate user and return tokens.

    Args:
        request: Login credentials
        db: Database session

    Returns:
        Login response with tokens and user info

    Raises:
        InvalidCredentialsError: If credentials are invalid
    """
    # Find user by email
    result = await db.execute(
        select(User).where(User.email == request.email)
    )
    user = result.scalar_one_or_none()

    # Verify user exists and password is correct
    if not user or not verify_password(request.password, user.hashed_password):
        raise InvalidCredentialsError()

    # Check if user is active
    if not user.is_active:
        raise InvalidCredentialsError("User account is disabled")

    # Create tokens
    tokens = create_token_pair(
        user_id=str(user.id),
        email=user.email,
        role=user.role,
        tenant_id=str(user.tenant_id),
    )

    return LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: TokenRefresh,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """
    Refresh access token using refresh token.

    Args:
        request: Refresh token
        db: Database session

    Returns:
        New token pair

    Raises:
        InvalidTokenError: If refresh token is invalid
    """
    # Decode refresh token
    payload = decode_token(request.refresh_token)

    if payload.get("type") != "refresh":
        raise InvalidCredentialsError("Invalid token type")

    user_id = payload.get("sub")
    if not user_id:
        raise InvalidCredentialsError("Invalid token payload")

    # Verify user still exists and is active
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise InvalidCredentialsError("User not found or inactive")

    # Create new tokens
    tokens = create_token_pair(
        user_id=str(user.id),
        email=user.email,
        role=user.role,
        tenant_id=str(user.tenant_id),
    )

    return TokenResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    current_user: User = Depends(get_current_user),
) -> None:
    """
    Logout current user.

    In a production system, this would invalidate the token
    by adding it to a blacklist in Redis.

    Args:
        current_user: Current authenticated user
    """
    # TODO: Implement token blacklisting in Redis
    pass


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """
    Get current user information.

    Args:
        current_user: Current authenticated user

    Returns:
        User information
    """
    return UserResponse.model_validate(current_user)
