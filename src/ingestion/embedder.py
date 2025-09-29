"""Embedding generation using sentence transformers"""

import logging

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from ..config import settings

logger = logging.getLogger(__name__)


class Embedder:
    """Generate embeddings for text using sentence transformers"""

    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or settings.embedding_model
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Loading embedding model: {self.model_name} on {self.device}")
        self.model = SentenceTransformer(self.model_name, device=self.device)
        logger.info(f"Embedding model loaded. Dimension: {self.model.get_sentence_embedding_dimension()}")

    def embed_text(self, text: str) -> np.ndarray:
        """Generate embedding for a single text"""
        embedding = self.model.encode(text, convert_to_numpy=True, show_progress_bar=False)
        return embedding

    def embed_batch(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        """Generate embeddings for multiple texts"""
        embeddings = self.model.encode(
            texts, convert_to_numpy=True, batch_size=batch_size, show_progress_bar=len(texts) > 10
        )
        logger.info(f"Generated {len(embeddings)} embeddings")
        return embeddings

    @property
    def embedding_dimension(self) -> int:
        """Get the dimension of embeddings"""
        return self.model.get_sentence_embedding_dimension()