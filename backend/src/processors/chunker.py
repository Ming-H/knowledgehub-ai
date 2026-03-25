"""Text chunker for document processing."""

from typing import List, Dict, Any, Optional
import re


class TextChunker:
    """Split text into overlapping chunks."""

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        separator: str = "\n\n"
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separator = separator

    def chunk(self, text: str) -> List[Dict[str, Any]]:
        """
        Split text into chunks.

        Args:
            text: Text to chunk

        Returns:
            List of chunk dictionaries with content and metadata
        """
        if not text:
            return []

        # Try to split by separator first
        if self.separator in text:
            return self._chunk_by_separator(text)

        # Fall back to character-based chunking
        return self._chunk_by_characters(text)

    def _chunk_by_separator(self, text: str) -> List[Dict[str, Any]]:
        """Chunk by paragraph/section separators."""
        sections = text.split(self.separator)
        chunks = []
        current_chunk = ""
        current_start = 0

        for section in sections:
            # If adding this section exceeds chunk size, save current chunk
            if len(current_chunk) + len(section) > self.chunk_size and current_chunk:
                chunks.append({
                    "content": current_chunk.strip(),
                    "start": current_start,
                    "end": current_start + len(current_chunk)
                })

                # Start new chunk with overlap
                overlap_text = current_chunk[-self.chunk_overlap:] if self.chunk_overlap > 0 else ""
                current_start = current_start + len(current_chunk) - len(overlap_text)
                current_chunk = overlap_text + section + self.separator
            else:
                current_chunk += section + self.separator

        # Don't forget the last chunk
        if current_chunk.strip():
            chunks.append({
                "content": current_chunk.strip(),
                "start": current_start,
                "end": current_start + len(current_chunk)
            })

        return chunks

    def _chunk_by_characters(self, text: str) -> List[Dict[str, Any]]:
        """Chunk by character count with overlap."""
        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size

            # Try to end at a sentence boundary
            if end < len(text):
                # Look for sentence end within a window
                window = text[end - 50:end + 50]
                sentence_ends = [
                    window.rfind("."),
                    window.rfind("!"),
                    window.rfind("?"),
                    window.rfind("\n")
                ]
                best_end = max(sentence_ends)
                if best_end > 0:
                    end = end - 50 + best_end + 1

            chunk_text = text[start:end]
            chunks.append({
                "content": chunk_text,
                "start": start,
                "end": end
            })

            # Move start with overlap
            start = end - self.chunk_overlap if end < len(text) else len(text)

        return chunks


class SemanticChunker:
    """Chunk text based on semantic similarity."""

    def __init__(
        self,
        embedding_model,
        similarity_threshold: float = 0.7,
        min_chunk_size: int = 100,
        max_chunk_size: int = 1000
    ):
        self.embedding_model = embedding_model
        self.similarity_threshold = similarity_threshold
        self.min_chunk_size = min_chunk_size
        self.max_chunk_size = max_chunk_size

    async def chunk(self, text: str) -> List[Dict[str, Any]]:
        """
        Chunk text based on semantic similarity.

        Groups sentences/paragraphs that are semantically similar.
        """
        # Split into sentences
        sentences = self._split_sentences(text)
        if not sentences:
            return []

        # Get embeddings for all sentences
        embeddings = await self.embedding_model.embed_documents(sentences)

        # Group by similarity
        chunks = []
        current_chunk_sentences = [sentences[0]]
        current_chunk_embedding = embeddings[0]

        for i in range(1, len(sentences)):
            similarity = self._cosine_similarity(
                current_chunk_embedding,
                embeddings[i]
            )

            current_text = " ".join(current_chunk_sentences)

            if (similarity >= self.similarity_threshold and
                len(current_text) < self.max_chunk_size):
                current_chunk_sentences.append(sentences[i])
                # Update chunk embedding (average)
                current_chunk_embedding = [
                    (a + b) / 2
                    for a, b in zip(current_chunk_embedding, embeddings[i])
                ]
            else:
                # Save current chunk and start new one
                if current_text:
                    chunks.append({
                        "content": current_text,
                        "sentences": len(current_chunk_sentences)
                    })
                current_chunk_sentences = [sentences[i]]
                current_chunk_embedding = embeddings[i]

        # Don't forget last chunk
        if current_chunk_sentences:
            chunks.append({
                "content": " ".join(current_chunk_sentences),
                "sentences": len(current_chunk_sentences)
            })

        return chunks

    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting
        pattern = r'(?<=[.!?])\s+'
        sentences = re.split(pattern, text)
        return [s.strip() for s in sentences if s.strip()]

    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        import math
        dot_product = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x ** 2 for x in a))
        norm_b = math.sqrt(sum(x ** 2 for x in b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot_product / (norm_a * norm_b)
