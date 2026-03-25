"""Document service for KnowledgeHub AI."""

from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
import os

from src.rag.embeddings.base import BaseEmbedding
from src.rag.retrievers.base import Retriever
from src.processors.chunker import TextChunker
from src.models.document import Document, DocumentChunk


class DocumentService:
    """Service for managing documents."""

    def __init__(
        self,
        embedding_model: BaseEmbedding,
        retriever: Retriever,
        chunker: Optional[TextChunker] = None
    ):
        self.embedding = embedding_model
        self.retriever = retriever
        self.chunker = chunker or TextChunker(
            chunk_size=500,
            chunk_overlap=50
        )
        self.documents: Dict[str, Document] = {}

    async def upload_document(
        self,
        file_content: bytes,
        filename: str,
        kb_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Document:
        """
        Upload and process a document.

        Args:
            file_content: Raw file content
            filename: Original filename
            kb_id: Knowledge base ID
            metadata: Additional metadata

        Returns:
            Created document
        """
        doc_id = str(uuid.uuid4())

        # Extract text based on file type
        text = await self._extract_text(file_content, filename)

        # Create document
        document = Document(
            id=doc_id,
            filename=filename,
            kb_id=kb_id,
            content=text,
            status="processing",
            created_at=datetime.utcnow(),
            metadata=metadata or {}
        )

        # Chunk the text
        chunks = self.chunker.chunk(text)
        document.chunks = [
            DocumentChunk(
                id=f"{doc_id}_{i}",
                content=chunk["content"],
                index=i,
                start_char=chunk.get("start", 0),
                end_char=chunk.get("end", len(chunk["content"]))
            )
            for i, chunk in enumerate(chunks)
        ]

        # Generate embeddings
        chunk_texts = [c.content for c in document.chunks]
        embeddings = await self.embedding.embed_documents(chunk_texts)

        # Index in vector store
        await self.retriever.index_documents(
            documents=[
                {
                    "content": c.content,
                    "source": filename,
                    "kb_id": kb_id,
                    "doc_id": doc_id,
                    "chunk_index": c.index
                }
                for c in document.chunks
            ],
            embeddings=embeddings
        )

        document.status = "indexed"
        self.documents[doc_id] = document

        return document

    async def _extract_text(self, content: bytes, filename: str) -> str:
        """Extract text from various file formats."""
        ext = os.path.splitext(filename)[1].lower()

        if ext == ".txt":
            return content.decode("utf-8")

        elif ext == ".md":
            return content.decode("utf-8")

        elif ext == ".pdf":
            # Try PyPDF2 or pdfplumber
            try:
                import pdfplumber
                import io
                text_parts = []
                with pdfplumber.open(io.BytesIO(content)) as pdf:
                    for page in pdf.pages:
                        text_parts.append(page.extract_text() or "")
                return "\n".join(text_parts)
            except ImportError:
                # Fallback
                return "PDF extraction requires pdfplumber. Install with: pip install pdfplumber"

        elif ext in [".doc", ".docx"]:
            try:
                import docx
                import io
                doc = docx.Document(io.BytesIO(content))
                return "\n".join([p.text for p in doc.paragraphs])
            except ImportError:
                return "DOCX extraction requires python-docx. Install with: pip install python-docx"

        else:
            # Try as plain text
            try:
                return content.decode("utf-8")
            except UnicodeDecodeError:
                return content.decode("latin-1")

    async def get_document(self, doc_id: str) -> Optional[Document]:
        """Get document by ID."""
        return self.documents.get(doc_id)

    async def delete_document(self, doc_id: str) -> bool:
        """Delete a document."""
        if doc_id not in self.documents:
            return False

        # Remove from vector store
        await self.retriever.delete_documents([doc_id])

        # Remove from memory
        del self.documents[doc_id]
        return True

    async def list_documents(
        self,
        kb_id: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Document]:
        """List documents with optional filtering."""
        docs = list(self.documents.values())

        if kb_id:
            docs = [d for d in docs if d.kb_id == kb_id]
        if status:
            docs = [d for d in docs if d.status == status]

        return docs
