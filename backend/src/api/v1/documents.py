"""
Document API endpoints.
"""

import os
import uuid
from typing import List, Optional
from uuid import UUID

import aiofiles
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import settings
from src.api.deps import get_current_user, require_editor
from src.core.exceptions import FileTooLargeError, InvalidFileTypeError, NotFoundError
from src.models import Document, DocumentStatus, KnowledgeBase, User
from src.models.base import get_db
from src.schemas import (
    DocumentBrief,
    DocumentProcessStatus,
    DocumentResponse,
    DocumentUpdate,
    FileUploadResponse,
    PaginatedResponse,
)

router = APIRouter(prefix="/knowledge-bases/{kb_id}/documents", tags=["Documents"])

# Allowed file types
ALLOWED_FILE_TYPES = {
    "pdf": ["application/pdf"],
    "docx": [
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ],
    "doc": ["application/msword"],
    "md": ["text/markdown", "text/x-markdown"],
    "html": ["text/html"],
    "txt": ["text/plain"],
    "csv": ["text/csv"],
    "json": ["application/json"],
}


@router.get("", response_model=PaginatedResponse[DocumentResponse])
async def list_documents(
    kb_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    file_type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PaginatedResponse[DocumentResponse]:
    """
    List documents in a knowledge base.

    Args:
        kb_id: Knowledge base ID
        page: Page number
        page_size: Items per page
        status_filter: Filter by status
        file_type: Filter by file type
        current_user: Current authenticated user
        db: Database session

    Returns:
        Paginated list of documents
    """
    # Verify knowledge base exists and user has access
    kb = await db.execute(
        select(KnowledgeBase).where(
            KnowledgeBase.id == kb_id,
            KnowledgeBase.tenant_id == current_user.tenant_id,
        )
    )
    if not kb.scalar_one_or_none():
        raise NotFoundError(resource="Knowledge base", resource_id=str(kb_id))

    # Build query
    query = select(Document).where(Document.kb_id == kb_id)

    if status_filter:
        query = query.where(Document.status == status_filter)
    if file_type:
        query = query.where(Document.file_type == file_type)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    # Apply pagination
    query = query.offset((page - 1) * page_size).limit(page_size)
    query = query.order_by(Document.created_at.desc())

    result = await db.execute(query)
    documents = result.scalars().all()

    return PaginatedResponse.create(
        items=[DocumentResponse.model_validate(doc) for doc in documents],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    kb_id: UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(require_editor),
    db: AsyncSession = Depends(get_db),
) -> FileUploadResponse:
    """
    Upload a document to a knowledge base.

    Args:
        kb_id: Knowledge base ID
        file: Uploaded file
        current_user: Current authenticated user
        db: Database session

    Returns:
        Upload response with document ID

    Raises:
        NotFoundError: If knowledge base not found
        FileTooLargeError: If file exceeds size limit
        InvalidFileTypeError: If file type not supported
    """
    # Verify knowledge base exists
    kb_result = await db.execute(
        select(KnowledgeBase).where(
            KnowledgeBase.id == kb_id,
            KnowledgeBase.tenant_id == current_user.tenant_id,
        )
    )
    kb = kb_result.scalar_one_or_none()
    if not kb:
        raise NotFoundError(resource="Knowledge base", resource_id=str(kb_id))

    # Check file size
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    max_size_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file_size > max_size_bytes:
        raise FileTooLargeError(
            size_mb=file_size / (1024 * 1024),
            max_size_mb=settings.MAX_UPLOAD_SIZE_MB,
        )

    # Determine file type
    file_ext = os.path.splitext(file.filename or "")[1].lower().lstrip(".")
    if file_ext not in ALLOWED_FILE_TYPES:
        raise InvalidFileTypeError(
            file_type=file_ext,
            supported_types=list(ALLOWED_FILE_TYPES.keys()),
        )

    # Generate storage path
    doc_id = uuid.uuid4()
    storage_dir = os.path.join(settings.STORAGE_LOCAL_PATH, str(kb_id))
    os.makedirs(storage_dir, exist_ok=True)
    storage_path = os.path.join(storage_dir, f"{doc_id}.{file_ext}")

    # Save file
    async with aiofiles.open(storage_path, "wb") as out_file:
        content = await file.read()
        await out_file.write(content)

    # Create document record
    document = Document(
        id=doc_id,
        kb_id=kb_id,
        filename=f"{doc_id}.{file_ext}",
        original_filename=file.filename,
        file_type=file_ext,
        file_size=file_size,
        storage_path=storage_path,
        title=os.path.splitext(file.filename or "")[0],
        status=DocumentStatus.PENDING.value,
        metadata={"uploaded_by": str(current_user.id)},
    )

    db.add(document)
    await db.commit()
    await db.refresh(document)

    # TODO: Trigger async document processing task

    return FileUploadResponse(
        document_id=document.id,
        filename=document.original_filename,
        file_type=document.file_type,
        file_size=document.file_size,
        status=document.status,
        message="Document uploaded successfully. Processing will begin shortly.",
    )


@router.get("/{doc_id}", response_model=DocumentResponse)
async def get_document(
    kb_id: UUID,
    doc_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> DocumentResponse:
    """
    Get a document by ID.

    Args:
        kb_id: Knowledge base ID
        doc_id: Document ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Document

    Raises:
        NotFoundError: If document not found
    """
    result = await db.execute(
        select(Document).where(
            Document.id == doc_id,
            Document.kb_id == kb_id,
        )
    )
    document = result.scalar_one_or_none()

    if not document:
        raise NotFoundError(resource="Document", resource_id=str(doc_id))

    return DocumentResponse.model_validate(document)


@router.put("/{doc_id}", response_model=DocumentResponse)
async def update_document(
    kb_id: UUID,
    doc_id: UUID,
    request: DocumentUpdate,
    current_user: User = Depends(require_editor),
    db: AsyncSession = Depends(get_db),
) -> DocumentResponse:
    """
    Update document metadata.

    Args:
        kb_id: Knowledge base ID
        doc_id: Document ID
        request: Update data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Updated document

    Raises:
        NotFoundError: If document not found
    """
    result = await db.execute(
        select(Document).where(
            Document.id == doc_id,
            Document.kb_id == kb_id,
        )
    )
    document = result.scalar_one_or_none()

    if not document:
        raise NotFoundError(resource="Document", resource_id=str(doc_id))

    # Update fields
    update_data = request.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "metadata":
            # Merge metadata
            current_metadata = document.metadata or {}
            current_metadata.update(value)
            setattr(document, field, current_metadata)
        else:
            setattr(document, field, value)

    await db.commit()
    await db.refresh(document)

    return DocumentResponse.model_validate(document)


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    kb_id: UUID,
    doc_id: UUID,
    current_user: User = Depends(require_editor),
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Delete a document.

    Args:
        kb_id: Knowledge base ID
        doc_id: Document ID
        current_user: Current authenticated user
        db: Database session

    Raises:
        NotFoundError: If document not found
    """
    result = await db.execute(
        select(Document).where(
            Document.id == doc_id,
            Document.kb_id == kb_id,
        )
    )
    document = result.scalar_one_or_none()

    if not document:
        raise NotFoundError(resource="Document", resource_id=str(doc_id))

    # Delete file from storage
    if os.path.exists(document.storage_path):
        os.remove(document.storage_path)

    # Delete from database
    await db.delete(document)
    await db.commit()


@router.post("/{doc_id}/reindex", response_model=FileUploadResponse)
async def reindex_document(
    kb_id: UUID,
    doc_id: UUID,
    current_user: User = Depends(require_editor),
    db: AsyncSession = Depends(get_db),
) -> FileUploadResponse:
    """
    Trigger reindexing of a document.

    Args:
        kb_id: Knowledge base ID
        doc_id: Document ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Response indicating reindexing started

    Raises:
        NotFoundError: If document not found
    """
    result = await db.execute(
        select(Document).where(
            Document.id == doc_id,
            Document.kb_id == kb_id,
        )
    )
    document = result.scalar_one_or_none()

    if not document:
        raise NotFoundError(resource="Document", resource_id=str(doc_id))

    # Update status to pending
    document.status = DocumentStatus.PENDING.value
    document.error_message = None
    await db.commit()

    # TODO: Trigger async reindexing task

    return FileUploadResponse(
        document_id=document.id,
        filename=document.original_filename,
        file_type=document.file_type,
        file_size=document.file_size,
        status=document.status,
        message="Document reindexing started.",
    )


@router.get("/{doc_id}/status", response_model=DocumentProcessStatus)
async def get_document_status(
    kb_id: UUID,
    doc_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> DocumentProcessStatus:
    """
    Get document processing status.

    Args:
        kb_id: Knowledge base ID
        doc_id: Document ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Processing status

    Raises:
        NotFoundError: If document not found
    """
    result = await db.execute(
        select(Document).where(
            Document.id == doc_id,
            Document.kb_id == kb_id,
        )
    )
    document = result.scalar_one_or_none()

    if not document:
        raise NotFoundError(resource="Document", resource_id=str(doc_id))

    # Calculate progress based on status
    progress_map = {
        DocumentStatus.PENDING.value: 0.0,
        DocumentStatus.PROCESSING.value: 0.5,
        DocumentStatus.INDEXED.value: 1.0,
        DocumentStatus.FAILED.value: 0.0,
    }

    return DocumentProcessStatus(
        document_id=document.id,
        status=document.status,
        progress=progress_map.get(document.status, 0.0),
        chunks_created=document.chunk_count,
        error_message=document.error_message,
        started_at=None,  # TODO: Track actual processing times
        completed_at=None,
    )
