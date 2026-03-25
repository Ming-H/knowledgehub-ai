"""
Document-related Pydantic schemas.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from src.schemas.common import BaseSchema, TimestampMixin


# Knowledge Base schemas
class KnowledgeBaseBase(BaseSchema):
    """Base knowledge base schema."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    icon: Optional[str] = Field(None, max_length=50)


class KnowledgeBaseCreate(KnowledgeBaseBase):
    """Schema for creating a knowledge base."""

    embedding_model: str = Field(default="bge-large-zh", max_length=100)
    embedding_dimension: int = Field(default=1024, ge=128, le=4096)
    chunk_size: int = Field(default=512, ge=100, le=2000)
    chunk_overlap: int = Field(default=50, ge=0, le=500)
    is_public: bool = False
    index_config: Optional[Dict[str, Any]] = None
    search_config: Optional[Dict[str, Any]] = None


class KnowledgeBaseUpdate(BaseSchema):
    """Schema for updating a knowledge base."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    icon: Optional[str] = Field(None, max_length=50)
    is_active: Optional[bool] = None
    is_public: Optional[bool] = None
    search_config: Optional[Dict[str, Any]] = None


class KnowledgeBaseResponse(KnowledgeBaseBase, TimestampMixin):
    """Schema for knowledge base response."""

    id: UUID
    tenant_id: UUID
    created_by: Optional[UUID]
    embedding_model: str
    embedding_dimension: int
    chunk_size: int
    chunk_overlap: int
    is_active: bool
    is_public: bool
    document_count: int
    total_chunks: int
    total_size_bytes: int


class KnowledgeBaseBrief(BaseSchema):
    """Brief knowledge base info."""

    id: UUID
    name: str
    description: Optional[str]
    document_count: int


class KnowledgeBaseStats(BaseSchema):
    """Knowledge base statistics."""

    document_count: int
    total_chunks: int
    total_size_bytes: int
    total_size_mb: float
    avg_chunks_per_doc: float
    file_types: Dict[str, int]
    last_updated: Optional[datetime]


# Document schemas
class DocumentBase(BaseSchema):
    """Base document schema."""

    title: Optional[str] = Field(None, max_length=500)


class DocumentCreate(DocumentBase):
    """Schema for creating a document (metadata only, file uploaded separately)."""

    metadata: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None


class DocumentUpdate(BaseSchema):
    """Schema for updating document metadata."""

    title: Optional[str] = Field(None, max_length=500)
    metadata: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None


class DocumentResponse(DocumentBase, TimestampMixin):
    """Schema for document response."""

    id: UUID
    kb_id: UUID
    filename: str
    original_filename: str
    file_type: str
    file_size: int
    storage_path: str
    status: str
    error_message: Optional[str]
    metadata: Dict[str, Any]
    chunk_count: int
    version: int


class DocumentBrief(BaseSchema):
    """Brief document info."""

    id: UUID
    filename: str
    file_type: str
    status: str
    chunk_count: int


# Chunk schemas
class ChunkBase(BaseSchema):
    """Base chunk schema."""

    content: str


class ChunkResponse(ChunkBase, TimestampMixin):
    """Schema for chunk response."""

    id: UUID
    doc_id: UUID
    kb_id: UUID
    position: int
    page_number: Optional[int]
    metadata: Dict[str, Any]
    embedding_status: str


class ChunkBrief(BaseSchema):
    """Brief chunk info for search results."""

    id: UUID
    doc_id: UUID
    content: str
    page_number: Optional[int]
    position: int


# File upload schemas
class FileUploadResponse(BaseSchema):
    """Response after file upload."""

    document_id: UUID
    filename: str
    file_type: str
    file_size: int
    status: str
    message: str


class DocumentProcessStatus(BaseSchema):
    """Document processing status."""

    document_id: UUID
    status: str
    progress: float  # 0.0 to 1.0
    chunks_created: int
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
