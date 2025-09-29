"""Text chunking utilities"""

import logging
from typing import Any

logger = logging.getLogger(__name__)


class TextSplitter:
    """Split text into chunks with overlap"""

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_text(self, text: str) -> list[str]:
        """Split text into chunks with overlap"""
        if not text:
            return []

        # Split by sentences first (basic sentence splitting)
        sentences = self._split_sentences(text)

        chunks = []
        current_chunk = []
        current_length = 0

        for sentence in sentences:
            sentence_length = len(sentence)

            # If single sentence is longer than chunk_size, split it
            if sentence_length > self.chunk_size:
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = []
                    current_length = 0

                # Split long sentence into smaller parts
                for i in range(0, sentence_length, self.chunk_size - self.chunk_overlap):
                    chunk = sentence[i : i + self.chunk_size]
                    chunks.append(chunk)
                continue

            # Check if adding this sentence would exceed chunk_size
            if current_length + sentence_length > self.chunk_size:
                if current_chunk:
                    chunks.append(" ".join(current_chunk))

                    # Keep overlap from previous chunk
                    overlap_text = " ".join(current_chunk)
                    if len(overlap_text) > self.chunk_overlap:
                        overlap_text = overlap_text[-self.chunk_overlap :]

                    # Start new chunk with overlap
                    current_chunk = [overlap_text] if overlap_text else []
                    current_length = len(overlap_text)

            current_chunk.append(sentence)
            current_length += sentence_length + 1  # +1 for space

        # Add remaining chunk
        if current_chunk:
            chunks.append(" ".join(current_chunk))

        logger.info(f"Split text into {len(chunks)} chunks")
        return chunks

    def _split_sentences(self, text: str) -> list[str]:
        """Basic sentence splitting"""
        # Simple sentence splitting by period, exclamation, and question marks
        # followed by space and capital letter
        import re

        sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text)
        return [s.strip() for s in sentences if s.strip()]

    def create_chunks_with_metadata(self, text: str, document_metadata: dict | None = None) -> list[dict[str, Any]]:
        """Create chunks with metadata"""
        chunks = self.split_text(text)
        result = []

        for idx, chunk in enumerate(chunks):
            chunk_metadata = {
                "chunk_index": idx,
                "chunk_length": len(chunk),
                **(document_metadata or {}),
            }
            result.append({"text": chunk, "metadata": chunk_metadata})

        return result