"""
Chat and search related Pydantic schemas.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from src.schemas.common import BaseSchema, TimestampMixin


# Search schemas
class SearchRequest(BaseSchema):
    """Schema for search request."""

    query: str = Field(..., min_length=1, max_length=2000)
    kb_ids: List[UUID] = Field(..., min_items=1)
    top_k: int = Field(default=10, ge=1, le=100)
    rerank: bool = True
    filters: Optional[List[Dict[str, Any]]] = None
    hybrid_alpha: Optional[float] = Field(None, ge=0.0, le=1.0)


class Citation(BaseSchema):
    """Citation schema for search results."""

    chunk_id: UUID
    doc_id: UUID
    doc_name: str
    content: str
    score: float
    page_number: Optional[int] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ChunkResult(BaseSchema):
    """Schema for a chunk search result."""

    chunk_id: UUID
    doc_id: UUID
    doc_name: str
    content: str
    score: float
    metadata: Dict[str, Any]
    page_number: Optional[int] = None
    position: int


class SearchResult(BaseSchema):
    """Schema for search response."""

    chunks: List[ChunkResult]
    total: int
    latency_ms: float
    query: str
    kb_ids: List[UUID]


class HybridSearchRequest(SearchRequest):
    """Schema for hybrid search request."""

    keyword_weight: float = Field(default=0.3, ge=0.0, le=1.0)
    vector_weight: float = Field(default=0.7, ge=0.0, le=1.0)
    graph_weight: Optional[float] = Field(None, ge=0.0, le=1.0)


# Chat schemas
class ChatSessionCreate(BaseSchema):
    """Schema for creating a chat session."""

    title: Optional[str] = Field(None, max_length=500)
    kb_ids: List[UUID] = Field(..., min_items=1)
    config: Optional[Dict[str, Any]] = None


class ChatSessionUpdate(BaseSchema):
    """Schema for updating a chat session."""

    title: Optional[str] = Field(None, max_length=500)
    is_active: Optional[str] = None


class ChatSessionResponse(BaseSchema, TimestampMixin):
    """Schema for chat session response."""

    id: UUID
    user_id: UUID
    title: Optional[str]
    kb_ids: List[UUID]
    config: Dict[str, Any]
    message_count: int
    total_tokens: int
    is_active: str


class ChatSessionBrief(BaseSchema):
    """Brief chat session info."""

    id: UUID
    title: Optional[str]
    message_count: int
    created_at: datetime
    updated_at: datetime


# Chat message schemas
class ChatRequest(BaseSchema):
    """Schema for chat completion request."""

    query: str = Field(..., min_length=1, max_length=10000)
    kb_ids: List[UUID] = Field(..., min_items=1)
    session_id: Optional[UUID] = None
    top_k: int = Field(default=5, ge=1, le=20)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2048, ge=100, le=8000)
    stream: bool = False
    citation: bool = True
    rerank: bool = True


class ChatMessageResponse(BaseSchema, TimestampMixin):
    """Schema for chat message response."""

    id: UUID
    session_id: UUID
    role: str
    content: str
    citations: List[Citation]
    prompt_tokens: int
    completion_tokens: int
    metadata: Dict[str, Any]


class TokenUsage(BaseSchema):
    """Token usage statistics."""

    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatResponse(BaseSchema):
    """Schema for chat completion response."""

    answer: str
    citations: List[Citation]
    session_id: UUID
    message_id: UUID
    model: str
    usage: TokenUsage
    latency_ms: float


class ChatHistoryResponse(BaseSchema):
    """Schema for chat history response."""

    session: ChatSessionResponse
    messages: List[ChatMessageResponse]


# Feedback schemas
class ChatFeedback(BaseSchema):
    """Schema for chat feedback."""

    message_id: UUID
    rating: int = Field(..., ge=-1, le=1)  # -1: negative, 0: neutral, 1: positive
    comment: Optional[str] = Field(None, max_length=1000)


# Streaming schemas
class StreamChunk(BaseSchema):
    """Schema for streaming chunk."""

    content: str
    done: bool = False
    citations: Optional[List[Citation]] = None


# Analytics schemas
class QueryStats(BaseSchema):
    """Query statistics."""

    total_queries: int
    avg_latency_ms: float
    avg_tokens: float
    positive_feedback_rate: float
    top_queries: List[Dict[str, Any]]


class DocumentStats(BaseSchema):
    """Document statistics."""

    total_documents: int
    total_chunks: int
    total_size_bytes: int
    by_status: Dict[str, int]
    by_type: Dict[str, int]
    recent_uploads: int
