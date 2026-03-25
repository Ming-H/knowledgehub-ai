"""LLM-based reranker."""

from typing import List, Dict, Any
import asyncio

from .base import Reranker


class LLMReranker(Reranker):
    """Reranker using LLM for relevance scoring."""

    def __init__(self, llm_client, model: str = "gpt-4-turbo-preview"):
        self.llm = llm_client
        self.model = model

    async def rerank(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """Rerank documents using LLM relevance scoring."""
        if len(documents) <= top_k:
            return documents

        # Score each document in parallel
        scoring_tasks = [
            self._score_relevance(query, doc)
            for doc in documents
        ]
        scores = await asyncio.gather(*scoring_tasks)

        # Combine documents with scores and sort
        scored_docs = list(zip(documents, scores))
        scored_docs.sort(key=lambda x: x[1], reverse=True)

        # Return top_k documents
        return [doc for doc, score in scored_docs[:top_k]]

    async def _score_relevance(self, query: str, document: Dict[str, Any]) -> float:
        """Score document relevance to query using LLM."""
        content = document.get("content", "")[:500]  # Limit content length

        prompt = f"""Rate the relevance of the following document to the query on a scale of 0 to 1.
Return ONLY a single number between 0 and 1.

Query: {query}

Document: {content}

Relevance score:"""

        try:
            response = await self.llm.generate(prompt, temperature=0.1, max_tokens=10)
            score = float(response.content.strip())
            return max(0.0, min(1.0, score))
        except Exception:
            # Fallback to original score
            return document.get("score", 0.5)
