"""Milvus vector store retriever."""

from typing import List, Dict, Any, Optional
from pymilvus import MilvusClient

from .base import Retriever


class MilvusRetriever(Retriever):
    """Milvus-based vector retriever."""

    def __init__(
        self,
        uri: str = "http://localhost:19530",
        collection_name: str = "knowledge_hub",
        token: Optional[str] = None
    ):
        self.client = MilvusClient(uri=uri, token=token)
        self.collection_name = collection_name
        self._ensure_collection()

    def _ensure_collection(self):
        """Ensure the collection exists."""
        if not self.client.has_collection(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                dimension=1536,  # Default for OpenAI embeddings
                auto_id=True
            )

    async def retrieve(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        kb_ids: Optional[List[str]] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant documents from Milvus."""
        filter_str = None
        if kb_ids:
            kb_filter = " || ".join([f'kb_id == "{kb_id}"' for kb_id in kb_ids])
            filter_str = f"({kb_filter})"

        results = self.client.search(
            collection_name=self.collection_name,
            data=[query_embedding],
            limit=top_k,
            filter=filter_str,
            output_fields=["content", "source", "kb_id", "doc_id", "chunk_index"]
        )

        documents = []
        for hits in results:
            for hit in hits:
                documents.append({
                    "id": hit.get("id"),
                    "score": hit.get("distance", 0.0),
                    "content": hit.get("entity", {}).get("content", ""),
                    "source": hit.get("entity", {}).get("source", ""),
                    "kb_id": hit.get("entity", {}).get("kb_id", ""),
                    "doc_id": hit.get("entity", {}).get("doc_id", ""),
                    "chunk_index": hit.get("entity", {}).get("chunk_index", 0)
                })

        return documents

    async def index_documents(
        self,
        documents: List[Dict[str, Any]],
        embeddings: List[List[float]]
    ) -> bool:
        """Index documents with embeddings in Milvus."""
        if len(documents) != len(embeddings):
            raise ValueError("Number of documents must match number of embeddings")

        data = []
        for doc, embedding in zip(documents, embeddings):
            data.append({
                "vector": embedding,
                "content": doc.get("content", ""),
                "source": doc.get("source", ""),
                "kb_id": doc.get("kb_id", ""),
                "doc_id": doc.get("doc_id", ""),
                "chunk_index": doc.get("chunk_index", 0)
            })

        self.client.insert(
            collection_name=self.collection_name,
            data=data
        )

        return True

    async def delete_documents(self, doc_ids: List[str]) -> bool:
        """Delete documents by IDs."""
        self.client.delete(
            collection_name=self.collection_name,
            filter=" || ".join([f'doc_id == "{doc_id}"' for doc_id in doc_ids])
        )
        return True

    async def delete_by_kb(self, kb_id: str) -> bool:
        """Delete all documents in a knowledge base."""
        self.client.delete(
            collection_name=self.collection_name,
            filter=f'kb_id == "{kb_id}"'
        )
        return True
