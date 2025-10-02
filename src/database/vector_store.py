"""Vector store operations using pgvector"""

import json
import logging
from typing import Any

import numpy as np
from psycopg2.extras import Json, RealDictCursor

from ..config import settings
from .connection import get_db_connection

logger = logging.getLogger(__name__)


class VectorStore:
    """Vector store for document embeddings using pgvector"""

    def __init__(self):
        self.embedding_dim = settings.embedding_dimension

    def add_document(self, filename: str, content: str, metadata: dict | None = None) -> int:
        """Add a document to the database"""
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO documents (filename, content, metadata)
                    VALUES (%s, %s, %s)
                    RETURNING id
                    """,
                    (filename, content, Json(metadata) if metadata else None),
                )
                doc_id = cur.fetchone()[0]
                conn.commit()
                logger.info(f"Added document {filename} with id {doc_id}")
                return doc_id

    def add_chunks(
        self,
        document_id: int,
        chunks: list[str],
        embeddings: np.ndarray,
        metadata: list[dict] | None = None,
    ) -> list[int]:
        """Add document chunks with embeddings"""
        if metadata is None:
            metadata = [{}] * len(chunks)

        chunk_ids = []
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                for idx, (chunk, embedding, meta) in enumerate(zip(chunks, embeddings, metadata)):
                    cur.execute(
                        """
                        INSERT INTO document_chunks (document_id, chunk_text, chunk_index, embedding, metadata)
                        VALUES (%s, %s, %s, %s, %s)
                        RETURNING id
                        """,
                        (document_id, chunk, idx, embedding.tolist(), Json(meta) if meta else None),
                    )
                    chunk_ids.append(cur.fetchone()[0])
                conn.commit()
                logger.info(f"Added {len(chunks)} chunks for document {document_id}")
        return chunk_ids

    def search_similar(
        self, query_embedding: np.ndarray, top_k: int = 20, document_id: int | None = None
    ) -> list[dict[str, Any]]:
        """Search for similar chunks using vector similarity"""
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                if document_id is not None:
                    query = """
                        SELECT
                            dc.id,
                            dc.chunk_text,
                            dc.chunk_index,
                            dc.metadata,
                            d.filename,
                            d.id as document_id,
                            1 - (dc.embedding <=> %s::vector) as similarity
                        FROM document_chunks dc
                        JOIN documents d ON dc.document_id = d.id
                        WHERE d.id = %s
                        ORDER BY dc.embedding <=> %s::vector
                        LIMIT %s
                    """
                    cur.execute(query, (query_embedding.tolist(), document_id, query_embedding.tolist(), top_k))
                else:
                    query = """
                        SELECT
                            dc.id,
                            dc.chunk_text,
                            dc.chunk_index,
                            dc.metadata,
                            d.filename,
                            d.id as document_id,
                            1 - (dc.embedding <=> %s::vector) as similarity
                        FROM document_chunks dc
                        JOIN documents d ON dc.document_id = d.id
                        ORDER BY dc.embedding <=> %s::vector
                        LIMIT %s
                    """
                    cur.execute(query, (query_embedding.tolist(), query_embedding.tolist(), top_k))

                results = cur.fetchall()
                return [dict(row) for row in results]

    def get_document(self, document_id: int) -> dict | None:
        """Get document by ID"""
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT id, filename, content, metadata, created_at, updated_at
                    FROM documents
                    WHERE id = %s
                    """,
                    (document_id,),
                )
                result = cur.fetchone()
                return dict(result) if result else None

    def get_all_documents(self) -> list[dict]:
        """Get all documents"""
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT d.id, d.filename, d.metadata, d.created_at,
                           COUNT(dc.id) as chunk_count
                    FROM documents d
                    LEFT JOIN document_chunks dc ON d.id = dc.document_id
                    GROUP BY d.id, d.filename, d.metadata, d.created_at
                    ORDER BY d.created_at DESC
                    """
                )
                results = cur.fetchall()
                return [dict(row) for row in results]

    def delete_document(self, document_id: int) -> bool:
        """Delete a document and its chunks"""
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM documents WHERE id = %s", (document_id,))
                deleted = cur.rowcount > 0
                conn.commit()
                if deleted:
                    logger.info(f"Deleted document {document_id}")
                return deleted

    def get_document_chunks(self, document_id: int) -> list[dict]:
        """Get all chunks for a document"""
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT id, chunk_text, chunk_index, metadata
                    FROM document_chunks
                    WHERE document_id = %s
                    ORDER BY chunk_index
                    """,
                    (document_id,),
                )
                results = cur.fetchall()
                return [dict(row) for row in results]