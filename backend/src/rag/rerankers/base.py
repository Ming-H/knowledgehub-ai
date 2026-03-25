"""Base reranker interface."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any


class Reranker(ABC):
    """Abstract base class for document rerankers."""

    @abstractmethod
    async def rerank(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """Rerank documents based on relevance to query."""
        pass
