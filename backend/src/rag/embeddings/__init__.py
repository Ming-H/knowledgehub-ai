"""
Embedding models package.
"""

from typing import Optional

from config.settings import settings
from src.rag.embeddings.base import BaseEmbedding
from src.rag.embeddings.bge import BGEEmbedding
from src.rag.embeddings.openai import OpenAIEmbedding


def get_embedding_model(
    model_name: Optional[str] = None,
    **kwargs,
) -> BaseEmbedding:
    """
    Factory function to get an embedding model.

    Args:
        model_name: Name of the embedding model
        **kwargs: Additional arguments to pass to the model constructor

    Returns:
        Embedding model instance
    """
    model_name = model_name or settings.EMBEDDING_MODEL

    # Determine model type from name
    if model_name.startswith("bge") or "bge" in model_name.lower():
        return BGEEmbedding(model_name=model_name, **kwargs)
    elif model_name.startswith("text-embedding") or "openai" in model_name.lower():
        return OpenAIEmbedding(model_name=model_name, **kwargs)
    else:
        # Default to BGE for Chinese models
        if any(c in model_name for c in ["zh", "chinese", "cn"]):
            return BGEEmbedding(model_name=model_name, **kwargs)
        # Default to OpenAI for other models
        return OpenAIEmbedding(model_name=model_name, **kwargs)


__all__ = [
    "BaseEmbedding",
    "BGEEmbedding",
    "OpenAIEmbedding",
    "get_embedding_model",
]
