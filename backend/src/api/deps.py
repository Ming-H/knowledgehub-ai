"""
API dependency injection utilities.
"""

from typing import Generator, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import AuthenticationError, NotFoundError, PermissionDeniedError
from src.models import User
from src.models.base import get_db
from src.core.security import decode_token

# Security scheme
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get the current authenticated user from the JWT token.

    Args:
        credentials: HTTP Bearer credentials
        db: Database session

    Returns:
        User object

    Raises:
        AuthenticationError: If authentication fails
    """
    if not credentials:
        raise AuthenticationError("Not authenticated")

    token = credentials.credentials

    try:
        payload = decode_token(token)
    except Exception:
        raise AuthenticationError("Invalid token")

    if payload.get("type") != "access":
        raise AuthenticationError("Invalid token type")

    user_id = payload.get("sub")
    if not user_id:
        raise AuthenticationError("Invalid token payload")

    # Fetch user from database
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise AuthenticationError("User not found")

    if not user.is_active:
        raise AuthenticationError("User is inactive")

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Get the current active user.

    Args:
        current_user: Current user from token

    Returns:
        Active user

    Raises:
        AuthenticationError: If user is not active
    """
    if not current_user.is_active:
        raise AuthenticationError("Inactive user")
    return current_user


async def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Get the current admin user.

    Args:
        current_user: Current user from token

    Returns:
        Admin user

    Raises:
        PermissionDeniedError: If user is not an admin
    """
    if not current_user.is_admin:
        raise PermissionDeniedError(resource="admin functions", action="access")
    return current_user


class RoleChecker:
    """
    Dependency for checking user roles.
    """

    def __init__(self, allowed_roles: list):
        self.allowed_roles = allowed_roles

    async def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        """
        Check if user has required role.

        Args:
            current_user: Current user

        Returns:
            User if role is allowed

        Raises:
            PermissionDeniedError: If user doesn't have required role
        """
        if current_user.is_superuser:
            return current_user

        if current_user.role not in self.allowed_roles:
            raise PermissionDeniedError(
                resource="this resource",
                action="access",
            )
        return current_user


# Common role checkers
require_editor = RoleChecker(["admin", "editor"])
require_admin = RoleChecker(["admin"])
