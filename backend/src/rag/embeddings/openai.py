"""
OpenAI embedding model implementation.
"""

from typing import List, Optional

from openai import AsyncOpenAI

from config.logging import get_logger
from config.settings import settings
from src.rag.embeddings.base import BaseEmbedding

logger = get_logger(__name__)


class OpenAIEmbedding(BaseEmbedding):
    """
    OpenAI embedding model implementation.

    Supports text-embedding-3-small, text-embedding-3-large, and
    text-embedding-ada-002 models.
    """

    # Model configurations
    MODEL_CONFIGS = {
        "text-embedding-3-small": {
            "dimension": 1536,
            "max_tokens": 8191,
        },
        "text-embedding-3-large": {
            "dimension": 3072,
            "max_tokens": 8191,
        },
        "text-embedding-ada-002": {
            "dimension": 1536,
            "max_tokens": 8191,
        },
    }

    def __init__(
        self,
        model_name: str = "text-embedding-3-small",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        batch_size: int = 100,
        dimensions: Optional[int] = None,
    ):
        """
        Initialize OpenAI embedding model.

        Args:
            model_name: Name of the OpenAI embedding model
            api_key: OpenAI API key (defaults to settings)
            base_url: API base URL (defaults to settings)
            batch_size: Batch size for API calls
            dimensions: Optional dimension reduction (for text-embedding-3 models)
        """
        config = self.MODEL_CONFIGS.get(model_name, {})
        dimension = dimensions or config.get("dimension", 1536)

        super().__init__(
            model_name=model_name,
            dimension=dimension,
            batch_size=batch_size,
        )

        self.api_key = api_key or settings.OPENAI_API_KEY
        self.base_url = base_url or settings.OPENAI_API_BASE
        self.dimensions = dimensions
        self.max_tokens = config.get("max_tokens", 8191)

        if not self.api_key:
            raise ValueError("OpenAI API key is required")

        # Initialize client
        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
        )

        logger.info(f"Initialized OpenAI embedding model: {model_name}")

    async def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Embed a list of documents.

        Args:
            texts: List of document texts

        Returns:
            List of embedding vectors
        """
        if not texts:
            return []

        all_embeddings = []

        # Process in batches
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i : i + self.batch_size]

            try:
                # Build request parameters
                params = {
                    "model": self.model_name,
                    "input": batch,
                    "encoding_format": "float",
                }

                # Add dimensions parameter for text-embedding-3 models
                if self.dimensions and "text-embedding-3" in self.model_name:
                    params["dimensions"] = self.dimensions

                response = await self.client.embeddings.create(**params)

                # Extract embeddings in order
                batch_embeddings = [item.embedding for item in response.data]
                all_embeddings.extend(batch_embeddings)

            except Exception as e:
                logger.error(f"OpenAI embedding error: {e}")
                raise

        return all_embeddings

    async def embed_query(self, query: str) -> List[float]:
        """
        Embed a single query.

        Args:
            query: Query text

        Returns:
            Embedding vector
        """
        embeddings = await self.embed_documents([query])
        return embeddings[0] if embeddings else []
