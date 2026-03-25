"""
BGE embedding model implementation.
"""

from typing import List, Optional

import numpy as np
from sentence_transformers import SentenceTransformer

from config.logging import get_logger
from src.rag.embeddings.base import BaseEmbedding

logger = get_logger(__name__)


class BGEEmbedding(BaseEmbedding):
    """
    BGE (BAAI General Embedding) model implementation.

    Supports BGE-large-zh, BGE-base-zh, and other BGE variants.
    """

    # Model configurations
    MODEL_CONFIGS = {
        "bge-large-zh": {
            "dimension": 1024,
            "max_length": 512,
            "model_path": "BAAI/bge-large-zh-v1.5",
        },
        "bge-base-zh": {
            "dimension": 768,
            "max_length": 512,
            "model_path": "BAAI/bge-base-zh-v1.5",
        },
        "bge-small-zh": {
            "dimension": 512,
            "max_length": 512,
            "model_path": "BAAI/bge-small-zh-v1.5",
        },
        "bge-large-en": {
            "dimension": 1024,
            "max_length": 512,
            "model_path": "BAAI/bge-large-en-v1.5",
        },
        "bge-m3": {
            "dimension": 1024,
            "max_length": 8192,
            "model_path": "BAAI/bge-m3",
        },
    }

    def __init__(
        self,
        model_name: str = "bge-large-zh",
        device: Optional[str] = None,
        batch_size: int = 32,
        normalize_embeddings: bool = True,
    ):
        """
        Initialize BGE embedding model.

        Args:
            model_name: Name of the BGE model variant
            device: Device to run the model on (cuda, cpu, etc.)
            batch_size: Batch size for encoding
            normalize_embeddings: Whether to normalize embeddings
        """
        # Get model config
        config = self.MODEL_CONFIGS.get(model_name, {})
        dimension = config.get("dimension", 1024)
        model_path = config.get("model_path", model_name)

        super().__init__(
            model_name=model_name,
            dimension=dimension,
            batch_size=batch_size,
        )

        self.device = device
        self.normalize_embeddings = normalize_embeddings
        self.max_length = config.get("max_length", 512)

        # Load model
        try:
            self.model = SentenceTransformer(
                model_path,
                device=device,
                trust_remote_code=True,
            )
            logger.info(f"Loaded BGE model: {model_path} on device: {device}")
        except Exception as e:
            logger.error(f"Failed to load BGE model: {e}")
            raise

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

        # Add instruction for documents (BGE recommendation)
        instruction = "为这个句子生成表示以用于检索相关文章："
        texts_with_instruction = [instruction + text for text in texts]

        # Encode in batches
        all_embeddings = []

        for i in range(0, len(texts_with_instruction), self.batch_size):
            batch = texts_with_instruction[i : i + self.batch_size]

            embeddings = self.model.encode(
                batch,
                normalize_embeddings=self.normalize_embeddings,
                show_progress_bar=False,
                convert_to_numpy=True,
            )

            all_embeddings.extend(embeddings.tolist())

        return all_embeddings

    async def embed_query(self, query: str) -> List[float]:
        """
        Embed a single query.

        Args:
            query: Query text

        Returns:
            Embedding vector
        """
        # Add instruction for queries (BGE recommendation)
        instruction = "为这个句子生成表示以用于检索相关文章："
        query_with_instruction = instruction + query

        embedding = self.model.encode(
            query_with_instruction,
            normalize_embeddings=self.normalize_embeddings,
            show_progress_bar=False,
            convert_to_numpy=True,
        )

        return embedding.tolist()
