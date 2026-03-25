"""
Base vector store interface.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class VectorRecord:
    """Record to be stored in the vector store."""

    id: str
    vector: List[float]
    metadata: Dict[str, Any]
    content: Optional[str] = None


@dataclass
class SearchResult:
    """Search result from vector store."""

    id: str
    score: float
    metadata: Dict[str, Any]
    content: Optional[str] = None


class BaseVectorStore(ABC):
    """
    Abstract base class for vector stores.

    All vector store implementations should inherit from this class
    and implement the required methods.
    """

    def __init__(
        self,
        collection_name: str,
        dimension: int,
    ):
        """
        Initialize the vector store.

        Args:
            collection_name: Name of the collection
            dimension: Dimension of the vectors
        """
        self.collection_name = collection_name
        self.dimension = dimension

    @abstractmethod
    async def create_collection(self, **kwargs) -> None:
        """
        Create a new collection.

        Args:
            **kwargs: Additional collection parameters
        """
        pass

    @abstractmethod
    async def delete_collection(self) -> None:
        """
        Delete the collection.
        """
        pass

    @abstractmethod
    async def collection_exists(self) -> bool:
        """
        Check if the collection exists.

        Returns:
            True if collection exists
        """
        pass

    @abstractmethod
    async def insert(
        self,
        records: List[VectorRecord],
        **kwargs,
    ) -> List[str]:
        """
        Insert vectors into the collection.

        Args:
            records: List of vector records to insert

        Returns:
            List of inserted record IDs
        """
        pass

    @abstractmethod
    async def delete(
        self,
        ids: Optional[List[str]] = None,
        filter_expr: Optional[str] = None,
    ) -> int:
        """
        Delete vectors from the collection.

        Args:
            ids: List of record IDs to delete
            filter_expr: Filter expression for conditional deletion

        Returns:
            Number of deleted records
        """
        pass

    @abstractmethod
    async def search(
        self,
        query_vector: List[float],
        top_k: int = 10,
        filter_expr: Optional[str] = None,
        **kwargs,
    ) -> List[SearchResult]:
        """
        Search for similar vectors.

        Args:
            query_vector: Query vector
            top_k: Number of results to return
            filter_expr: Filter expression for results

        Returns:
            List of search results
        """
        pass

    @abstractmethod
    async def get_by_ids(
        self,
        ids: List[str],
    ) -> List[VectorRecord]:
        """
        Get records by IDs.

        Args:
            ids: List of record IDs

        Returns:
            List of vector records
        """
        pass

    @abstractmethod
    async def count(self, filter_expr: Optional[str] = None) -> int:
        """
        Count records in the collection.

        Args:
            filter_expr: Filter expression

        Returns:
            Number of records
        """
        pass
