"""
Tenant model for multi-tenancy support.
"""

from sqlalchemy import JSON, Column, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from src.models.base import Base, TimestampMixin, UUIDMixin


class Tenant(Base, UUIDMixin, TimestampMixin):
    """
    Tenant model for multi-tenancy.

    Each organization/company is a tenant with isolated data.
    """

    __tablename__ = "tenants"

    name = Column(String(255), nullable=False, unique=True)
    slug = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)

    # Tenant configuration
    config = Column(JSON, default=dict, nullable=False)
    # Example config:
    # {
    #     "max_users": 100,
    #     "max_knowledge_bases": 10,
    #     "max_documents": 10000,
    #     "features": ["knowledge_graph", "hybrid_search"],
    #     "llm_provider": "openai",
    #     "embedding_model": "bge-large-zh"
    # }

    # Subscription info
    plan = Column(String(50), default="free", nullable=False)
    # Plans: free, starter, professional, enterprise

    # Status
    is_active = Column(String(20), default="active", nullable=False)
    # Statuses: active, suspended, cancelled

    # Relationships
    users = relationship("User", back_populates="tenant", lazy="selectin")
    knowledge_bases = relationship("KnowledgeBase", back_populates="tenant", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Tenant {self.name}>"
