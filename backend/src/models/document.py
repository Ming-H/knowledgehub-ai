"""
Document model for storing uploaded documents.
"""

from enum import Enum
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.knowledge_base import KnowledgeBase


class DocumentStatus(str, Enum):
    """Document processing status."""

    PENDING = "pending"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"
    DELETED = "deleted"


class DocumentType(str, Enum):
    """Supported document types."""

    PDF = "pdf"
    DOCX = "docx"
    DOC = "doc"
    MARKDOWN = "md"
    HTML = "html"
    TXT = "txt"
    CSV = "csv"
    JSON = "json"


class Document(Base, UUIDMixin, TimestampMixin):
    """
    Document model.

    Represents an uploaded document that has been processed and indexed.
    """

    __tablename__ = "documents"

    # Knowledge base association
    kb_id = Column(
        UUID(as_uuid=True),
        ForeignKey("knowledge_bases.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # File info
    filename = Column(String(500), nullable=False)
    original_filename = Column(String(500), nullable=False)
    file_type = Column(String(20), nullable=False)
    file_size = Column(Integer, nullable=False)  # in bytes
    storage_path = Column(String(1000), nullable=False)

    # Content
    title = Column(String(500), nullable=True)
    content_hash = Column(String(64), nullable=True)  # SHA-256

    # Processing status
    status = Column(String(20), default=DocumentStatus.PENDING.value, nullable=False)
    error_message = Column(Text, nullable=True)

    # Processing info
    processing_started_at = Column(String, nullable=True)
    processing_completed_at = Column(String, nullable=True)

    # Metadata
    metadata = Column(JSON, default=dict, nullable=False)
    # Example metadata:
    # {
    #     "author": "John Doe",
    #     "created_date": "2024-01-15",
    #     "page_count": 42,
    #     "word_count": 15000,
    #     "language": "zh",
    #     "source": "upload",
    #     "tags": ["policy", "hr"]
    # }

    # Statistics (denormalized for performance)
    chunk_count = Column(Integer, default=0, nullable=False)

    # Version control
    version = Column(Integer, default=1, nullable=False)
    parent_id = Column(UUID(as_uuid=True), nullable=True)

    # Relationships
    knowledge_base = relationship("KnowledgeBase", back_populates="documents", lazy="selectin")
    chunks = relationship(
        "Chunk",
        back_populates="document",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Document {self.filename}>"

    @property
    def is_processed(self) -> bool:
        """Check if document has been processed."""
        return self.status == DocumentStatus.INDEXED.value

    @property
    def is_processing(self) -> bool:
        """Check if document is currently being processed."""
        return self.status == DocumentStatus.PROCESSING.value

    @property
    def has_failed(self) -> bool:
        """Check if document processing has failed."""
        return self.status == DocumentStatus.FAILED.value
