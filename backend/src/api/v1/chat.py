"""
Chat API endpoints.
"""

import time
import uuid
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.deps import get_current_user
from src.core.exceptions import NotFoundError
from src.models import ChatMessage, ChatSession, KnowledgeBase, MessageRole, User
from src.models.base import get_db
from src.schemas import (
    ChatFeedback,
    ChatHistoryResponse,
    ChatMessageResponse,
    ChatRequest,
    ChatResponse,
    ChatSessionBrief,
    ChatSessionCreate,
    ChatSessionResponse,
    ChatSessionUpdate,
    Citation,
    PaginatedResponse,
    SuccessResponse,
    TokenUsage,
)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/sessions", response_model=ChatSessionResponse, status_code=201)
async def create_chat_session(
    request: ChatSessionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ChatSessionResponse:
    """
    Create a new chat session.

    Args:
        request: Session creation data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Created session

    Raises:
        NotFoundError: If knowledge base not found
    """
    # Verify knowledge bases exist
    for kb_id in request.kb_ids:
        kb = await db.execute(
            select(KnowledgeBase).where(
                KnowledgeBase.id == kb_id,
                KnowledgeBase.tenant_id == current_user.tenant_id,
            )
        )
        if not kb.scalar_one_or_none():
            raise NotFoundError(resource="Knowledge base", resource_id=str(kb_id))

    # Create session
    session = ChatSession(
        user_id=current_user.id,
        title=request.title,
        kb_ids=request.kb_ids,
        config=request.config or {
            "temperature": 0.7,
            "max_tokens": 2048,
            "top_k": 5,
            "rerank_enabled": True,
            "citation_enabled": True,
        },
    )

    db.add(session)
    await db.commit()
    await db.refresh(session)

    return ChatSessionResponse.model_validate(session)


@router.get("/sessions", response_model=PaginatedResponse[ChatSessionBrief])
async def list_chat_sessions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_active: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PaginatedResponse[ChatSessionBrief]:
    """
    List chat sessions for the current user.

    Args:
        page: Page number
        page_size: Items per page
        is_active: Filter by active status
        current_user: Current authenticated user
        db: Database session

    Returns:
        Paginated list of sessions
    """
    query = select(ChatSession).where(ChatSession.user_id == current_user.id)

    if is_active:
        query = query.where(ChatSession.is_active == is_active)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    # Apply pagination
    query = query.offset((page - 1) * page_size).limit(page_size)
    query = query.order_by(ChatSession.updated_at.desc())

    result = await db.execute(query)
    sessions = result.scalars().all()

    return PaginatedResponse.create(
        items=[ChatSessionBrief.model_validate(s) for s in sessions],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/sessions/{session_id}", response_model=ChatHistoryResponse)
async def get_chat_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ChatHistoryResponse:
    """
    Get a chat session with its message history.

    Args:
        session_id: Session ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Session with messages

    Raises:
        NotFoundError: If session not found
    """
    result = await db.execute(
        select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.user_id == current_user.id,
        )
    )
    session = result.scalar_one_or_none()

    if not session:
        raise NotFoundError(resource="Chat session", resource_id=str(session_id))

    # Get messages
    messages_result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at)
    )
    messages = messages_result.scalars().all()

    return ChatHistoryResponse(
        session=ChatSessionResponse.model_validate(session),
        messages=[ChatMessageResponse.model_validate(m) for m in messages],
    )


@router.delete("/sessions/{session_id}", response_model=SuccessResponse)
async def delete_chat_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SuccessResponse:
    """
    Delete a chat session.

    Args:
        session_id: Session ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Success response

    Raises:
        NotFoundError: If session not found
    """
    result = await db.execute(
        select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.user_id == current_user.id,
        )
    )
    session = result.scalar_one_or_none()

    if not session:
        raise NotFoundError(resource="Chat session", resource_id=str(session_id))

    await db.delete(session)
    await db.commit()

    return SuccessResponse(message="Chat session deleted successfully")


@router.post("/completions", response_model=ChatResponse)
async def chat_completion(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ChatResponse:
    """
    Perform a single-turn chat completion.

    This is a stateless endpoint that doesn't require a session.
    Use /sessions/{session_id}/messages for multi-turn conversations.

    Args:
        request: Chat request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Chat response with answer and citations
    """
    start_time = time.time()

    # Verify knowledge bases exist
    for kb_id in request.kb_ids:
        kb = await db.execute(
            select(KnowledgeBase).where(
                KnowledgeBase.id == kb_id,
                KnowledgeBase.tenant_id == current_user.tenant_id,
            )
        )
        if not kb.scalar_one_or_none():
            raise NotFoundError(resource="Knowledge base", resource_id=str(kb_id))

    # TODO: Implement actual RAG pipeline
    # 1. Search for relevant chunks
    # 2. Rerank results if enabled
    # 3. Build prompt with context
    # 4. Call LLM
    # 5. Extract citations

    # Placeholder response
    answer = "This is a placeholder response. The RAG pipeline is not yet implemented."
    citations: List[Citation] = []

    latency_ms = (time.time() - start_time) * 1000

    return ChatResponse(
        answer=answer,
        citations=citations,
        session_id=uuid.uuid4(),  # Temporary session ID for stateless requests
        message_id=uuid.uuid4(),
        model="gpt-4o",
        usage=TokenUsage(
            prompt_tokens=0,
            completion_tokens=0,
            total_tokens=0,
        ),
        latency_ms=latency_ms,
    )


@router.post("/sessions/{session_id}/messages", response_model=ChatResponse)
async def send_message(
    session_id: UUID,
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ChatResponse:
    """
    Send a message in a chat session (multi-turn conversation).

    Args:
        session_id: Session ID
        request: Chat request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Chat response

    Raises:
        NotFoundError: If session not found
    """
    start_time = time.time()

    # Verify session exists
    session_result = await db.execute(
        select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.user_id == current_user.id,
        )
    )
    session = session_result.scalar_one_or_none()

    if not session:
        raise NotFoundError(resource="Chat session", resource_id=str(session_id))

    # Save user message
    user_message = ChatMessage(
        session_id=session_id,
        role=MessageRole.USER.value,
        content=request.query,
    )
    db.add(user_message)

    # TODO: Implement actual RAG pipeline with conversation history

    # Placeholder response
    answer = "This is a placeholder response. The RAG pipeline is not yet implemented."
    citations: List[Citation] = []

    # Save assistant message
    assistant_message = ChatMessage(
        session_id=session_id,
        role=MessageRole.ASSISTANT.value,
        content=answer,
        citations=[c.model_dump() for c in citations],
        prompt_tokens=0,
        completion_tokens=0,
    )
    db.add(assistant_message)

    # Update session stats
    session.message_count += 2
    session.total_tokens += 0

    await db.commit()
    await db.refresh(assistant_message)

    latency_ms = (time.time() - start_time) * 1000

    return ChatResponse(
        answer=answer,
        citations=citations,
        session_id=session_id,
        message_id=assistant_message.id,
        model="gpt-4o",
        usage=TokenUsage(
            prompt_tokens=0,
            completion_tokens=0,
            total_tokens=0,
        ),
        latency_ms=latency_ms,
    )


@router.post("/feedback", response_model=SuccessResponse)
async def submit_feedback(
    request: ChatFeedback,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SuccessResponse:
    """
    Submit feedback for a chat message.

    Args:
        request: Feedback data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Success response

    Raises:
        NotFoundError: If message not found
    """
    result = await db.execute(
        select(ChatMessage).where(ChatMessage.id == request.message_id)
    )
    message = result.scalar_one_or_none()

    if not message:
        raise NotFoundError(resource="Message", resource_id=str(request.message_id))

    message.feedback = request.rating
    message.feedback_comment = request.comment

    await db.commit()

    return SuccessResponse(message="Feedback submitted successfully")
