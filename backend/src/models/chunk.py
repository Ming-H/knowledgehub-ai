"""
Chunk model for storing document chunks with embeddings.
"""

from typing import TYPE_CHECKING, Optional

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.document import Document


class Chunk(Base, UUIDMixin, TimestampMixin):
    """
    Chunk model.

    Represents a chunk of text from a document, stored for vector retrieval.
    The actual embedding vectors are stored in Milvus, this model stores
    metadata and the original text content.
    """

    __tablename__ = "chunks"

    # Document association
    doc_id = Column(
        UUID(as_uuid=True),
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Knowledge base association (for efficient querying)
    kb_id = Column(
        UUID(as_uuid=True),
        ForeignKey("knowledge_bases.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Content
    content = Column(Text, nullable=False)
    content_hash = Column(String(64), nullable=True)  # SHA-256 of content

    # Position info
    position = Column(Integer, nullable=False)  # Position in document
    page_number = Column(Integer, nullable=True)  # For PDFs
    start_char = Column(Integer, nullable=True)  # Start character position
    end_char = Column(Integer, nullable=True)  # End character position

    # Vector info
    vector_id = Column(String(100), nullable=True)  # ID in Milvus
    embedding_status = Column(String(20), default="pending", nullable=False)
    # Statuses: pending, embedded, failed

    # Metadata
    metadata = Column(JSON, default=dict, nullable=False)
    # Example metadata:
    # {
    #     "heading": "Introduction",
    #     "section": "1.1",
    #     "prev_chunk_id": "uuid",
    #     "next_chunk_id": "uuid",
    #     "token_count": 150,
    #     "has_code": false,
    #     "has_table": false
    # }

    # Relationships
    document = relationship("Document", back_populates="chunks", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Chunk {self.id} (doc: {self.doc_id}, pos: {self.position})>"

    @property
    def is_embedded(self) -> bool:
        """Check if chunk has been embedded."""
        return self.embedding_status == "embedded"
