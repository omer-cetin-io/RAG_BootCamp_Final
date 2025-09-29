"""Vector similarity retrieval"""

import logging
from typing import Any

import numpy as np

from ..config import settings
from ..database import VectorStore
from ..ingestion import Embedder

logger = logging.getLogger(__name__)


class Retriever:
    """Retrieve relevant documents using vector similarity"""

    def __init__(self, vector_store: VectorStore | None = None, embedder: Embedder | None = None):
        self.vector_store = vector_store or VectorStore()
        self.embedder = embedder or Embedder()

    def retrieve(self, query: str, top_k: int | None = None) -> list[dict[str, Any]]:
        """Retrieve top-k most similar documents"""
        if top_k is None:
            top_k = settings.top_k_retrieval

        # Generate query embedding
        query_embedding = self.embedder.embed_text(query)

        # Search for similar chunks
        results = self.vector_store.search_similar(query_embedding, top_k=top_k)

        logger.info(f"Retrieved {len(results)} candidates for query: {query[:50]}...")
        return results

    def retrieve_from_document(
        self, query: str, document_id: int, top_k: int | None = None
    ) -> list[dict[str, Any]]:
        """Retrieve top-k most similar chunks from a specific document"""
        if top_k is None:
            top_k = settings.top_k_retrieval

        # Generate query embedding
        query_embedding = self.embedder.embed_text(query)

        # Search within specific document
        results = self.vector_store.search_similar(query_embedding, top_k=top_k, document_id=document_id)

        logger.info(f"Retrieved {len(results)} candidates from document {document_id}")
        return results