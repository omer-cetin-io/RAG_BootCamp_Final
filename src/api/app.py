"""FastAPI application for RAG system"""

import logging
import os
import shutil
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ..config import settings
from ..database import VectorStore, init_db
from ..ingestion import DocumentLoader, Embedder, TextSplitter
from ..retrieval import Reranker, Retriever
from ..utils import setup_logger

# Setup logging
logger = setup_logger("rag_api")

# Initialize FastAPI app
app = FastAPI(
    title="RAG System API",
    description="RAG System with PostgreSQL pgvector and MonoQwen2-VL reranking",
    version="0.1.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
vector_store = VectorStore()
embedder = None
text_splitter = None
retriever = None
reranker = None


# Pydantic models
class QueryRequest(BaseModel):
    query: str
    top_k: int | None = None
    top_n: int | None = None
    document_id: int | None = None


class QueryResponse(BaseModel):
    query: str
    results: list[dict]
    retrieved_count: int
    reranked_count: int


class DocumentResponse(BaseModel):
    id: int
    filename: str
    chunk_count: int
    created_at: str


class IngestResponse(BaseModel):
    document_id: int
    filename: str
    chunk_count: int
    message: str


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global embedder, text_splitter, retriever, reranker

    logger.info("Starting RAG API...")

    # Initialize database
    init_db()

    # Create upload directory
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(exist_ok=True)

    # Initialize components
    logger.info("Initializing embedder...")
    embedder = Embedder()

    logger.info("Initializing text splitter...")
    text_splitter = TextSplitter(chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap)

    logger.info("Initializing retriever...")
    retriever = Retriever(vector_store=vector_store, embedder=embedder)

    logger.info("Initializing reranker...")
    reranker = Reranker()

    logger.info("RAG API started successfully!")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "message": "RAG System API",
        "version": "0.1.0",
    }


@app.post("/ingest", response_model=IngestResponse)
async def ingest_document(file: UploadFile = File(...)):
    """Ingest a document into the RAG system"""
    try:
        # Validate file type
        allowed_extensions = [".pdf", ".txt", ".docx"]
        file_ext = Path(file.filename).suffix.lower()

        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400, detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )

        # Save uploaded file
        upload_dir = Path(settings.upload_dir)
        file_path = upload_dir / file.filename

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"Uploaded file saved: {file_path}")

        # Load document
        content = DocumentLoader.load(file_path)

        # Add document to database
        doc_id = vector_store.add_document(filename=file.filename, content=content, metadata={"file_path": str(file_path)})

        # Split into chunks
        chunks = text_splitter.split_text(content)

        # Generate embeddings
        embeddings = embedder.embed_batch(chunks)

        # Add chunks to database
        vector_store.add_chunks(document_id=doc_id, chunks=chunks, embeddings=embeddings)

        logger.info(f"Document ingested successfully: {file.filename} (ID: {doc_id})")

        return IngestResponse(
            document_id=doc_id,
            filename=file.filename,
            chunk_count=len(chunks),
            message="Document ingested successfully",
        )

    except Exception as e:
        logger.error(f"Error ingesting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """Query the RAG system"""
    try:
        # Retrieve candidates
        if request.document_id is not None:
            candidates = retriever.retrieve_from_document(
                query=request.query, document_id=request.document_id, top_k=request.top_k
            )
        else:
            candidates = retriever.retrieve(query=request.query, top_k=request.top_k)

        if not candidates:
            return QueryResponse(
                query=request.query, results=[], retrieved_count=0, reranked_count=0
            )

        # Rerank results
        reranked = reranker.rerank(query=request.query, documents=candidates, top_n=request.top_n)

        return QueryResponse(
            query=request.query,
            results=reranked,
            retrieved_count=len(candidates),
            reranked_count=len(reranked),
        )

    except Exception as e:
        logger.error(f"Error querying documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents", response_model=list[DocumentResponse])
async def get_documents():
    """Get all documents"""
    try:
        documents = vector_store.get_all_documents()
        return [
            DocumentResponse(
                id=doc["id"],
                filename=doc["filename"],
                chunk_count=doc["chunk_count"],
                created_at=doc["created_at"].isoformat(),
            )
            for doc in documents
        ]
    except Exception as e:
        logger.error(f"Error getting documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents/{document_id}")
async def get_document(document_id: int):
    """Get a specific document"""
    try:
        document = vector_store.get_document(document_id)
        if document is None:
            raise HTTPException(status_code=404, detail="Document not found")
        return document
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/documents/{document_id}")
async def delete_document(document_id: int):
    """Delete a document"""
    try:
        success = vector_store.delete_document(document_id)
        if not success:
            raise HTTPException(status_code=404, detail="Document not found")
        return {"message": "Document deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents/{document_id}/chunks")
async def get_document_chunks(document_id: int):
    """Get all chunks for a document"""
    try:
        chunks = vector_store.get_document_chunks(document_id)
        return {"document_id": document_id, "chunks": chunks, "count": len(chunks)}
    except Exception as e:
        logger.error(f"Error getting document chunks: {e}")
        raise HTTPException(status_code=500, detail=str(e))