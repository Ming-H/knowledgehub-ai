"""Base retriever interface."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class Retriever(ABC):
    """Abstract base class for document retrievers."""

    @abstractmethod
    async def retrieve(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        kb_ids: Optional[List[str]] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant documents based on query embedding."""
        pass

    @abstractmethod
    async def index_documents(
        self,
        documents: List[Dict[str, Any]],
        embeddings: List[List[float]]
    ) -> bool:
        """Index documents with their embeddings."""
        pass

    @abstractmethod
    async def delete_documents(self, doc_ids: List[str]) -> bool:
        """Delete documents by IDs."""
        pass
