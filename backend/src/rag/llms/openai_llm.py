"""OpenAI LLM implementation for RAG."""

from typing import Optional, AsyncGenerator
from openai import AsyncOpenAI

from .base import LLM


RAG_SYSTEM_PROMPT = """You are an intelligent assistant that answers questions based on the provided context.
Follow these guidelines:
1. Answer ONLY based on the provided context
2. If the context doesn't contain enough information, say so clearly
3. Be concise but comprehensive
4. Cite sources when appropriate using [1], [2], etc.
5. Don't make up information not in the context"""


class OpenAILLM(LLM):
    """OpenAI GPT model for RAG."""

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4-turbo-preview",
        temperature: float = 0.7
    ):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature

    async def generate(
        self,
        question: str,
        context: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate answer using OpenAI."""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": RAG_SYSTEM_PROMPT},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}
            ],
            temperature=temperature or self.temperature,
            max_tokens=max_tokens or 2048
        )

        return response.choices[0].message.content or ""

    async def generate_stream(
        self,
        question: str,
        context: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> AsyncGenerator[str, None]:
        """Generate streaming answer using OpenAI."""
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": RAG_SYSTEM_PROMPT},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}
            ],
            temperature=temperature or self.temperature,
            max_tokens=max_tokens or 2048,
            stream=True
        )

        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
