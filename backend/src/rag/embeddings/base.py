"""
Base embedding model interface.
"""

from abc import ABC, abstractmethod
from typing import List, Optional


class BaseEmbedding(ABC):
    """
    Abstract base class for embedding models.

    All embedding model implementations should inherit from this class
    and implement the embed_documents and embed_query methods.
    """

    def __init__(
        self,
        model_name: str,
        dimension: int,
        batch_size: int = 32,
    ):
        """
        Initialize the embedding model.

        Args:
            model_name: Name or path of the model
            dimension: Dimension of the embedding vectors
            batch_size: Batch size for encoding
        """
        self.model_name = model_name
        self.dimension = dimension
        self.batch_size = batch_size

    @abstractmethod
    async def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Embed a list of documents.

        Args:
            texts: List of document texts to embed

        Returns:
            List of embedding vectors
        """
        pass

    @abstractmethod
    async def embed_query(self, query: str) -> List[float]:
        """
        Embed a single query.

        Args:
            query: Query text to embed

        Returns:
            Embedding vector
        """
        pass

    def get_dimension(self) -> int:
        """
        Get the dimension of the embedding vectors.

        Returns:
            Dimension of the vectors
        """
        return self.dimension

    def get_model_name(self) -> str:
        """
        Get the model name.

        Returns:
            Model name
        """
        return self.model_name
