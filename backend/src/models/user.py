"""
User model for authentication and authorization.
"""

from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, Column, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.knowledge_base import KnowledgeBase
    from src.models.tenant import Tenant


class User(Base, UUIDMixin, TimestampMixin):
    """
    User model.

    Represents a user in the system with authentication and authorization info.
    """

    __tablename__ = "users"

    # Tenant association
    tenant_id = Column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Authentication
    email = Column(String(255), nullable=False, index=True)
    username = Column(String(100), nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)

    # Profile
    full_name = Column(String(255), nullable=True)
    avatar_url = Column(String(500), nullable=True)

    # Role and permissions
    role = Column(String(50), default="viewer", nullable=False)
    # Roles: admin, editor, viewer

    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)

    # OAuth info (if using SSO)
    oauth_provider = Column(String(50), nullable=True)
    oauth_id = Column(String(255), nullable=True)

    # Preferences
    preferences = Column(String, default="{}", nullable=False)

    # Relationships
    tenant = relationship("Tenant", back_populates="users", lazy="selectin")
    knowledge_bases = relationship(
        "KnowledgeBase", back_populates="created_by_user", lazy="selectin"
    )
    chat_sessions = relationship("ChatSession", back_populates="user", lazy="selectin")

    def __repr__(self) -> str:
        return f"<User {self.email}>"

    @property
    def is_admin(self) -> bool:
        """Check if user is an admin."""
        return self.role == "admin" or self.is_superuser

    @property
    def is_editor(self) -> bool:
        """Check if user can edit."""
        return self.role in ["admin", "editor"] or self.is_superuser
