"""
Chat models for conversation history and messages.
"""

from enum import Enum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSON, JSONB, UUID
from sqlalchemy.orm import relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.user import User


class MessageRole(str, Enum):
    """Chat message roles."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


class ChatSession(Base, UUIDMixin, TimestampMixin):
    """
    Chat session model.

    Represents a conversation session with context and history.
    """

    __tablename__ = "chat_sessions"

    # User association
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Session info
    title = Column(String(500), nullable=True)
    summary = Column(Text, nullable=True)

    # Knowledge bases used in this session
    kb_ids = Column(ARRAY(UUID), default=list, nullable=False)

    # Configuration
    config = Column(JSON, default=dict, nullable=False)
    # Example:
    # {
    #     "temperature": 0.7,
    #     "max_tokens": 2048,
    #     "top_k": 5,
    #     "rerank_enabled": true,
    #     "citation_enabled": true
    # }

    # Statistics
    message_count = Column(Integer, default=0, nullable=False)
    total_tokens = Column(Integer, default=0, nullable=False)

    # Status
    is_active = Column(String(10), default="active", nullable=False)
    # Statuses: active, archived, deleted

    # Relationships
    user = relationship("User", back_populates="chat_sessions", lazy="selectin")
    messages = relationship(
        "ChatMessage",
        back_populates="session",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="ChatMessage.created_at",
    )

    def __repr__(self) -> str:
        return f"<ChatSession {self.id}>"


class ChatMessage(Base, UUIDMixin, TimestampMixin):
    """
    Chat message model.

    Represents a single message in a chat session.
    """

    __tablename__ = "chat_messages"

    # Session association
    session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("chat_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Message content
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)

    # For assistant messages
    citations = Column(JSONB, default=list, nullable=False)
    # Example citations:
    # [
    #     {
    #         "chunk_id": "uuid",
    #         "doc_id": "uuid",
    #         "doc_name": "document.pdf",
    #         "content": "Referenced text...",
    #         "score": 0.95,
    #         "page_number": 5
    #     }
    # ]

    # Token usage
    prompt_tokens = Column(Integer, default=0, nullable=False)
    completion_tokens = Column(Integer, default=0, nullable=False)

    # Metadata
    metadata = Column(JSONB, default=dict, nullable=False)
    # Example:
    # {
    #     "model": "gpt-4o",
    #     "latency_ms": 1500,
    #     "rerank_scores": [...],
    #     "retrieved_chunks": ["uuid1", "uuid2"]
    # }

    # Feedback
    feedback = Column(Integer, nullable=True)  # 1 = positive, -1 = negative
    feedback_comment = Column(Text, nullable=True)

    # Relationships
    session = relationship("ChatSession", back_populates="messages", lazy="selectin")

    def __repr__(self) -> str:
        return f"<ChatMessage {self.id} ({self.role})>"

    @property
    def is_user_message(self) -> bool:
        """Check if this is a user message."""
        return self.role == MessageRole.USER.value

    @property
    def is_assistant_message(self) -> bool:
        """Check if this is an assistant message."""
        return self.role == MessageRole.ASSISTANT.value

    @property
    def total_tokens(self) -> int:
        """Get total tokens used."""
        return self.prompt_tokens + self.completion_tokens
