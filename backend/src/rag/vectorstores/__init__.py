"""
Vector stores package.
"""

from typing import Optional

from config.settings import settings
from src.rag.vectorstores.base import BaseVectorStore, SearchResult, VectorRecord
from src.rag.vectorstores.milvus import MilvusVectorStore


def get_vector_store(
    collection_name: str,
    dimension: Optional[int] = None,
    store_type: str = "milvus",
    **kwargs,
) -> BaseVectorStore:
    """
    Factory function to get a vector store.

    Args:
        collection_name: Name of the collection
        dimension: Dimension of vectors
        store_type: Type of vector store
        **kwargs: Additional arguments

    Returns:
        Vector store instance
    """
    dimension = dimension or settings.EMBEDDING_DIMENSION

    if store_type == "milvus":
        return MilvusVectorStore(
            collection_name=collection_name,
            dimension=dimension,
            **kwargs,
        )
    else:
        raise ValueError(f"Unsupported vector store type: {store_type}")


__all__ = [
    "BaseVectorStore",
    "VectorRecord",
    "SearchResult",
    "MilvusVectorStore",
    "get_vector_store",
]
