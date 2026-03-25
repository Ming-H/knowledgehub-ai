"""Base LLM interface for RAG."""

from abc import ABC, abstractmethod
from typing import Optional, AsyncGenerator


class LLM(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    async def generate(
        self,
        question: str,
        context: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate answer based on question and context."""
        pass

    @abstractmethod
    async def generate_stream(
        self,
        question: str,
        context: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> AsyncGenerator[str, None]:
        """Generate streaming answer."""
        pass
