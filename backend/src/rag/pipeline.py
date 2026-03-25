"""RAG Pipeline - Retrieval-Augmented Generation."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel

from src.rag.embeddings.base import EmbeddingModel
from src.rag.retrievers.base import Retriever
from src.rag.rerankers.base import Reranker
from src.rag.llms.base import LLM


class RAGConfig(BaseModel):
    """RAG pipeline configuration."""
    top_k: int = 5
    rerank_top_k: int = 3
    temperature: float = 0.7
    max_tokens: int = 2048
    include_sources: bool = True


class RAGResult(BaseModel):
    """Result from RAG query."""
    answer: str
    sources: List[Dict[str, Any]] = []
    confidence: float = 0.0
    metadata: Dict[str, Any] = {}


class RAGPipeline:
    """
    Complete RAG pipeline:
    Query -> Embedding -> Retrieval -> Reranking -> LLM Generation
    """

    def __init__(
        self,
        embedding_model: EmbeddingModel,
        retriever: Retriever,
        reranker: Optional[Reranker] = None,
        llm: Optional[LLM] = None,
        config: Optional[RAGConfig] = None
    ):
        self.embedding_model = embedding_model
        self.retriever = retriever
        self.reranker = reranker
        self.llm = llm
        self.config = config or RAGConfig()

    async def query(
        self,
        question: str,
        kb_ids: Optional[List[str]] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> RAGResult:
        """
        Execute RAG query.

        Args:
            question: User question
            kb_ids: Knowledge base IDs to search
            filters: Additional filters

        Returns:
            RAGResult with answer and sources
        """
        # 1. Embed the query
        query_embedding = await self.embedding_model.embed_text(question)

        # 2. Retrieve relevant documents
        retrieved_docs = await self.retriever.retrieve(
            query_embedding=query_embedding,
            top_k=self.config.top_k,
            kb_ids=kb_ids,
            filters=filters
        )

        if not retrieved_docs:
            return RAGResult(
                answer="I couldn't find any relevant information to answer your question.",
                sources=[],
                confidence=0.0
            )

        # 3. Rerank if reranker available
        if self.reranker:
            reranked_docs = await self.reranker.rerank(
                query=question,
                documents=retrieved_docs,
                top_k=self.config.rerank_top_k
            )
        else:
            reranked_docs = retrieved_docs[:self.config.rerank_top_k]

        # 4. Build context
        context = self._build_context(reranked_docs)

        # 5. Generate answer using LLM
        if self.llm:
            answer = await self.llm.generate(
                question=question,
                context=context
            )
        else:
            # Fallback: return most relevant chunk
            answer = reranked_docs[0].get("content", "No answer available.")

        return RAGResult(
            answer=answer,
            sources=[{
                "content": doc.get("content", "")[:200],
                "source": doc.get("source", ""),
                "score": doc.get("score", 0.0)
            } for doc in reranked_docs] if self.config.include_sources else [],
            confidence=self._calculate_confidence(reranked_docs),
            metadata={
                "num_retrieved": len(retrieved_docs),
                "num_reranked": len(reranked_docs)
            }
        )

    def _build_context(self, documents: List[Dict[str, Any]]) -> str:
        """Build context string from retrieved documents."""
        context_parts = []
        for i, doc in enumerate(documents, 1):
            source = doc.get("source", "Unknown")
            content = doc.get("content", "")
            context_parts.append(f"[{i}] Source: {source}\n{content}\n")
        return "\n".join(context_parts)

    def _calculate_confidence(self, documents: List[Dict[str, Any]]) -> float:
        """Calculate confidence score based on retrieval scores."""
        if not documents:
            return 0.0
        scores = [doc.get("score", 0.5) for doc in documents]
        return sum(scores) / len(scores)
