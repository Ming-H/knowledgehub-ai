"""Chat service for KnowledgeHub AI."""

from typing import List, Optional, Dict, Any, AsyncGenerator
from datetime import datetime
import uuid

from src.rag.pipeline import RAGPipeline, RAGResult
from src.models.chat import Conversation, Message


class ChatService:
    """Service for handling chat interactions with RAG."""

    def __init__(self, rag_pipeline: RAGPipeline):
        self.rag = rag_pipeline
        self.conversations: Dict[str, Conversation] = {}

    async def chat(
        self,
        message: str,
        conversation_id: Optional[str] = None,
        kb_ids: Optional[List[str]] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Process a chat message and return response.

        Args:
            message: User message
            conversation_id: Conversation ID (creates new if None)
            kb_ids: Knowledge base IDs to search
            stream: Whether to stream the response

        Returns:
            Response with answer and metadata
        """
        # Get or create conversation
        if not conversation_id:
            conversation_id = str(uuid.uuid4())
            self.conversations[conversation_id] = Conversation(
                id=conversation_id,
                messages=[],
                created_at=datetime.utcnow()
            )

        conversation = self.conversations[conversation_id]

        # Add user message
        user_message = Message(
            role="user",
            content=message,
            timestamp=datetime.utcnow()
        )
        conversation.messages.append(user_message)

        # Query RAG pipeline
        result = await self.rag.query(
            question=message,
            kb_ids=kb_ids
        )

        # Add assistant message
        assistant_message = Message(
            role="assistant",
            content=result.answer,
            timestamp=datetime.utcnow(),
            metadata={"sources": result.sources, "confidence": result.confidence}
        )
        conversation.messages.append(assistant_message)

        return {
            "conversation_id": conversation_id,
            "answer": result.answer,
            "sources": result.sources,
            "confidence": result.confidence,
            "metadata": result.metadata
        }

    async def chat_stream(
        self,
        message: str,
        conversation_id: Optional[str] = None,
        kb_ids: Optional[List[str]] = None
    ) -> AsyncGenerator[str, None]:
        """
        Stream chat response.

        Yields:
            Chunks of the response
        """
        # Get or create conversation
        if not conversation_id:
            conversation_id = str(uuid.uuid4())
            self.conversations[conversation_id] = Conversation(
                id=conversation_id,
                messages=[],
                created_at=datetime.utcnow()
            )

        conversation = self.conversations[conversation_id]

        # Add user message
        user_message = Message(
            role="user",
            content=message,
            timestamp=datetime.utcnow()
        )
        conversation.messages.append(user_message)

        # For now, yield the full answer
        # TODO: Implement true streaming
        result = await self.rag.query(
            question=message,
            kb_ids=kb_ids
        )

        yield f"data: {result.answer}\n\n"

    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """Get conversation by ID."""
        return self.conversations.get(conversation_id)

    def get_history(self, conversation_id: str) -> List[Dict[str, Any]]:
        """Get conversation history."""
        conversation = self.conversations.get(conversation_id)
        if not conversation:
            return []

        return [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in conversation.messages
        ]

    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation."""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
            return True
        return False
