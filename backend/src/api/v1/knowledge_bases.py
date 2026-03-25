"""
Knowledge Base API endpoints.
"""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.deps import get_current_user, require_editor
from src.core.exceptions import AlreadyExistsError, NotFoundError
from src.models import Document, KnowledgeBase, User
from src.models.base import get_db
from src.schemas import (
    KnowledgeBaseBrief,
    KnowledgeBaseCreate,
    KnowledgeBaseResponse,
    KnowledgeBaseStats,
    KnowledgeBaseUpdate,
    PaginatedResponse,
)

router = APIRouter(prefix="/knowledge-bases", tags=["Knowledge Bases"])


@router.get("", response_model=PaginatedResponse[KnowledgeBaseResponse])
async def list_knowledge_bases(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PaginatedResponse[KnowledgeBaseResponse]:
    """
    List all knowledge bases for the current tenant.

    Args:
        page: Page number
        page_size: Items per page
        is_active: Filter by active status
        current_user: Current authenticated user
        db: Database session

    Returns:
        Paginated list of knowledge bases
    """
    # Build query
    query = select(KnowledgeBase).where(
        KnowledgeBase.tenant_id == current_user.tenant_id
    )

    if is_active is not None:
        query = query.where(KnowledgeBase.is_active == is_active)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    # Apply pagination
    query = query.offset((page - 1) * page_size).limit(page_size)
    query = query.order_by(KnowledgeBase.created_at.desc())

    result = await db.execute(query)
    knowledge_bases = result.scalars().all()

    return PaginatedResponse.create(
        items=[KnowledgeBaseResponse.model_validate(kb) for kb in knowledge_bases],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=KnowledgeBaseResponse, status_code=status.HTTP_201_CREATED)
async def create_knowledge_base(
    request: KnowledgeBaseCreate,
    current_user: User = Depends(require_editor),
    db: AsyncSession = Depends(get_db),
) -> KnowledgeBaseResponse:
    """
    Create a new knowledge base.

    Args:
        request: Knowledge base creation data
        current_user: Current authenticated user (must be editor or admin)
        db: Database session

    Returns:
        Created knowledge base

    Raises:
        AlreadyExistsError: If knowledge base name already exists
    """
    # Check for duplicate name
    existing = await db.execute(
        select(KnowledgeBase).where(
            KnowledgeBase.tenant_id == current_user.tenant_id,
            KnowledgeBase.name == request.name,
        )
    )
    if existing.scalar_one_or_none():
        raise AlreadyExistsError(resource="Knowledge base", field="name", value=request.name)

    # Create knowledge base
    kb = KnowledgeBase(
        tenant_id=current_user.tenant_id,
        created_by=current_user.id,
        name=request.name,
        description=request.description,
        icon=request.icon,
        embedding_model=request.embedding_model,
        embedding_dimension=request.embedding_dimension,
        chunk_size=request.chunk_size,
        chunk_overlap=request.chunk_overlap,
        is_public=request.is_public,
        index_config=request.index_config or {},
        search_config=request.search_config or {},
    )

    db.add(kb)
    await db.commit()
    await db.refresh(kb)

    return KnowledgeBaseResponse.model_validate(kb)


@router.get("/{kb_id}", response_model=KnowledgeBaseResponse)
async def get_knowledge_base(
    kb_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> KnowledgeBaseResponse:
    """
    Get a knowledge base by ID.

    Args:
        kb_id: Knowledge base ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Knowledge base

    Raises:
        NotFoundError: If knowledge base not found
    """
    result = await db.execute(
        select(KnowledgeBase).where(
            KnowledgeBase.id == kb_id,
            KnowledgeBase.tenant_id == current_user.tenant_id,
        )
    )
    kb = result.scalar_one_or_none()

    if not kb:
        raise NotFoundError(resource="Knowledge base", resource_id=str(kb_id))

    return KnowledgeBaseResponse.model_validate(kb)


@router.put("/{kb_id}", response_model=KnowledgeBaseResponse)
async def update_knowledge_base(
    kb_id: UUID,
    request: KnowledgeBaseUpdate,
    current_user: User = Depends(require_editor),
    db: AsyncSession = Depends(get_db),
) -> KnowledgeBaseResponse:
    """
    Update a knowledge base.

    Args:
        kb_id: Knowledge base ID
        request: Update data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Updated knowledge base

    Raises:
        NotFoundError: If knowledge base not found
    """
    result = await db.execute(
        select(KnowledgeBase).where(
            KnowledgeBase.id == kb_id,
            KnowledgeBase.tenant_id == current_user.tenant_id,
        )
    )
    kb = result.scalar_one_or_none()

    if not kb:
        raise NotFoundError(resource="Knowledge base", resource_id=str(kb_id))

    # Update fields
    update_data = request.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(kb, field, value)

    await db.commit()
    await db.refresh(kb)

    return KnowledgeBaseResponse.model_validate(kb)


@router.delete("/{kb_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_knowledge_base(
    kb_id: UUID,
    current_user: User = Depends(require_editor),
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Delete a knowledge base.

    Args:
        kb_id: Knowledge base ID
        current_user: Current authenticated user
        db: Database session

    Raises:
        NotFoundError: If knowledge base not found
    """
    result = await db.execute(
        select(KnowledgeBase).where(
            KnowledgeBase.id == kb_id,
            KnowledgeBase.tenant_id == current_user.tenant_id,
        )
    )
    kb = result.scalar_one_or_none()

    if not kb:
        raise NotFoundError(resource="Knowledge base", resource_id=str(kb_id))

    await db.delete(kb)
    await db.commit()


@router.get("/{kb_id}/stats", response_model=KnowledgeBaseStats)
async def get_knowledge_base_stats(
    kb_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> KnowledgeBaseStats:
    """
    Get statistics for a knowledge base.

    Args:
        kb_id: Knowledge base ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Knowledge base statistics

    Raises:
        NotFoundError: If knowledge base not found
    """
    result = await db.execute(
        select(KnowledgeBase).where(
            KnowledgeBase.id == kb_id,
            KnowledgeBase.tenant_id == current_user.tenant_id,
        )
    )
    kb = result.scalar_one_or_none()

    if not kb:
        raise NotFoundError(resource="Knowledge base", resource_id=str(kb_id))

    # Get file type distribution
    file_types_result = await db.execute(
        select(Document.file_type, func.count(Document.id))
        .where(Document.kb_id == kb_id)
        .group_by(Document.file_type)
    )
    file_types = dict(file_types_result.all())

    # Get last updated
    last_doc = await db.execute(
        select(Document)
        .where(Document.kb_id == kb_id)
        .order_by(Document.updated_at.desc())
        .limit(1)
    )
    last_doc_obj = last_doc.scalar_one_or_none()

    return KnowledgeBaseStats(
        document_count=kb.document_count,
        total_chunks=kb.total_chunks,
        total_size_bytes=kb.total_size_bytes,
        total_size_mb=kb.total_size_bytes / (1024 * 1024),
        avg_chunks_per_doc=kb.total_chunks / kb.document_count if kb.document_count > 0 else 0,
        file_types=file_types,
        last_updated=last_doc_obj.updated_at if last_doc_obj else None,
    )
