"""
Knowledge Base model for managing document collections.
"""

from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.document import Document
    from src.models.tenant import Tenant
    from src.models.user import User


class KnowledgeBase(Base, UUIDMixin, TimestampMixin):
    """
    Knowledge Base model.

    A knowledge base is a collection of documents that can be queried together.
    Each knowledge base has its own embedding model and chunking settings.
    """

    __tablename__ = "knowledge_bases"

    # Tenant association
    tenant_id = Column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Creator
    created_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Basic info
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    icon = Column(String(50), nullable=True)

    # Embedding configuration
    embedding_model = Column(String(100), default="bge-large-zh", nullable=False)
    embedding_dimension = Column(Integer, default=1024, nullable=False)

    # Chunking configuration
    chunk_size = Column(Integer, default=512, nullable=False)
    chunk_overlap = Column(Integer, default=50, nullable=False)

    # Vector store configuration
    vector_collection_name = Column(String(100), nullable=True)
    # Collection name in Milvus

    # Index configuration
    index_config = Column(JSON, default=dict, nullable=False)
    # Example:
    # {
    #     "index_type": "IVF_FLAT",
    #     "metric_type": "COSINE",
    #     "nlist": 1024
    # }

    # Search configuration
    search_config = Column(JSON, default=dict, nullable=False)
    # Example:
    # {
    #     "default_top_k": 10,
    #     "rerank_enabled": true,
    #     "hybrid_search_enabled": false,
    #     "hybrid_alpha": 0.5
    # }

    # Statistics (denormalized for performance)
    document_count = Column(Integer, default=0, nullable=False)
    total_chunks = Column(Integer, default=0, nullable=False)
    total_size_bytes = Column(Integer, default=0, nullable=False)

    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_public = Column(Boolean, default=False, nullable=False)

    # Relationships
    tenant = relationship("Tenant", back_populates="knowledge_bases", lazy="selectin")
    created_by_user = relationship("User", back_populates="knowledge_bases", lazy="selectin")
    documents = relationship(
        "Document",
        back_populates="knowledge_base",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<KnowledgeBase {self.name}>"

    @property
    def vector_collection(self) -> str:
        """Get the Milvus collection name for this knowledge base."""
        if self.vector_collection_name:
            return self.vector_collection_name
        return f"kb_{str(self.id).replace('-', '_')}"
