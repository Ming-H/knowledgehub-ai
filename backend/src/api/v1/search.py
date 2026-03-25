"""
Search API endpoints.
"""

import time
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.deps import get_current_user
from src.core.exceptions import NotFoundError
from src.models import Document, KnowledgeBase, User
from src.models.base import get_db
from src.schemas import (
    ChunkResult,
    HybridSearchRequest,
    SearchRequest,
    SearchResult,
)

router = APIRouter(prefix="/search", tags=["Search"])


@router.post("", response_model=SearchResult)
async def search(
    request: SearchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SearchResult:
    """
    Perform semantic search across knowledge bases.

    Args:
        request: Search request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Search results

    Raises:
        NotFoundError: If knowledge base not found
    """
    start_time = time.time()

    # Verify knowledge bases exist and user has access
    for kb_id in request.kb_ids:
        kb = await db.execute(
            select(KnowledgeBase).where(
                KnowledgeBase.id == kb_id,
                KnowledgeBase.tenant_id == current_user.tenant_id,
            )
        )
        if not kb.scalar_one_or_none():
            raise NotFoundError(resource="Knowledge base", resource_id=str(kb_id))

    # TODO: Implement actual vector search with Milvus
    # For now, return empty results
    chunks: List[ChunkResult] = []

    latency_ms = (time.time() - start_time) * 1000

    return SearchResult(
        chunks=chunks,
        total=len(chunks),
        latency_ms=latency_ms,
        query=request.query,
        kb_ids=request.kb_ids,
    )


@router.post("/hybrid", response_model=SearchResult)
async def hybrid_search(
    request: HybridSearchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SearchResult:
    """
    Perform hybrid search (vector + keyword + optional graph).

    Args:
        request: Hybrid search request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Search results

    Raises:
        NotFoundError: If knowledge base not found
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

    # TODO: Implement actual hybrid search
    # 1. Vector search with Milvus
    # 2. Keyword search with Elasticsearch
    # 3. Graph search with Neo4j (if graph_weight is set)
    # 4. RRF (Reciprocal Rank Fusion) to combine results

    chunks: List[ChunkResult] = []

    latency_ms = (time.time() - start_time) * 1000

    return SearchResult(
        chunks=chunks,
        total=len(chunks),
        latency_ms=latency_ms,
        query=request.query,
        kb_ids=request.kb_ids,
    )
