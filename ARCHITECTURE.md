# System Architecture

## Overview

The RAG system implements a two-stage retrieval pipeline combining fast vector similarity search with intelligent reranking for optimal results.

## Component Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface Layer                     │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────┐                                        │
│  │   Streamlit Web UI   │  ← User interactions                   │
│  │  (Port 8501)         │                                        │
│  └──────────┬───────────┘                                        │
│             │ HTTP Requests                                      │
└─────────────┼─────────────────────────────────────────────────────┘
              │
┌─────────────▼─────────────────────────────────────────────────────┐
│                      Application Layer                            │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────┐                                        │
│  │   FastAPI Backend    │                                        │
│  │   (Port 8000)        │                                        │
│  │                      │                                        │
│  │  Endpoints:          │                                        │
│  │  • POST /ingest      │  ← Document upload                     │
│  │  • POST /query       │  ← RAG queries                         │
│  │  • GET /documents    │  ← List docs                           │
│  │  • DELETE /documents │  ← Remove docs                         │
│  └──────────┬───────────┘                                        │
│             │                                                     │
└─────────────┼─────────────────────────────────────────────────────┘
              │
      ┌───────┴────────┐
      │                │
┌─────▼──────┐  ┌──────▼──────────────────────────────────────────┐
│            │  │        Processing Components                     │
│ PostgreSQL │  ├──────────────────────────────────────────────────┤
│ + pgvector │  │                                                  │
│            │  │  ┌────────────────┐  ┌──────────────────┐       │
│ Tables:    │  │  │   Embedder     │  │  Text Splitter   │       │
│ • documents│◄─┤  │                │  │                  │       │
│ • chunks   │  │  │ Model:         │  │ Chunk: 500       │       │
│            │  │  │ all-MiniLM-L6  │  │ Overlap: 50      │       │
│ Indexes:   │  │  │ Dimension: 384 │  │                  │       │
│ • IVFFlat  │  │  └────────────────┘  └──────────────────┘       │
│            │  │                                                  │
│            │  │  ┌────────────────────────────────────────┐     │
│            │  │  │      Document Loaders                  │     │
│            │  │  │  • PDF (pypdf)                         │     │
│            │  │  │  • TXT (native)                        │     │
│            │  │  │  • DOCX (python-docx)                  │     │
│            │  │  └────────────────────────────────────────┘     │
└────────────┘  └───────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│                    Retrieval Pipeline                            │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  User Query                                                      │
│      │                                                           │
│      ▼                                                           │
│  ┌─────────────────┐                                            │
│  │  Query Embedding │ ← sentence-transformers                   │
│  └────────┬─────────┘                                            │
│           │                                                      │
│           ▼                                                      │
│  ┌─────────────────────────┐                                    │
│  │  Stage 1: Vector Search  │                                    │
│  │                          │                                    │
│  │  • Cosine similarity     │                                    │
│  │  • pgvector IVFFlat      │                                    │
│  │  • Returns Top-K (20)    │                                    │
│  └────────┬─────────────────┘                                    │
│           │                                                      │
│           ▼                                                      │
│  ┌─────────────────────────┐                                    │
│  │  Stage 2: Reranking      │                                    │
│  │                          │                                    │
│  │  Model: MonoQwen2-VL     │                                    │
│  │  • Query-doc relevance   │                                    │
│  │  • Score: 0-1 scale      │                                    │
│  │  • Returns Top-N (5)     │                                    │
│  └────────┬─────────────────┘                                    │
│           │                                                      │
│           ▼                                                      │
│      Final Results                                               │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Document Ingestion Flow

```
File Upload (UI/API)
    │
    ▼
┌──────────────────┐
│  File Validation │ ← Check file type, size
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Document Loader │ ← Extract text
└────────┬─────────┘  (PDF/TXT/DOCX specific)
         │
         ▼
┌──────────────────┐
│   Text Splitter  │ ← Create chunks
└────────┬─────────┘  with overlap
         │
         ▼
┌──────────────────┐
│     Embedder     │ ← Generate vectors
└────────┬─────────┘  (batch processing)
         │
         ▼
┌──────────────────┐
│   PostgreSQL     │ ← Store chunks +
└──────────────────┘  embeddings
```

### 2. Query Flow

```
User Query (UI/API)
    │
    ▼
┌──────────────────┐
│  Query Embedding │ ← Convert to vector
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Vector Search   │ ← Cosine similarity
└────────┬─────────┘  Top-K candidates
         │
         ▼
┌──────────────────┐
│    Reranker      │ ← Score relevance
└────────┬─────────┘  with MonoQwen2-VL
         │
         ▼
┌──────────────────┐
│  Top-N Results   │ ← Return to user
└──────────────────┘
```

## Technology Stack

### Frontend
- **Streamlit**: Interactive web UI
  - Document upload interface
  - Query interface with results display
  - Document management
  - Analytics dashboard

### Backend
- **FastAPI**: REST API server
  - Async request handling
  - Automatic API documentation
  - CORS support
  - File upload handling

### Database
- **PostgreSQL 15+**: Relational database
  - Document metadata storage
  - Transactional support
- **pgvector**: Vector similarity extension
  - Efficient cosine similarity search
  - IVFFlat indexing
  - 384-dimensional vectors

### ML/AI Components

#### Embedding Model
- **Model**: sentence-transformers/all-MiniLM-L6-v2
- **Dimension**: 384
- **Type**: Dense retrieval
- **Speed**: Fast inference
- **Quality**: Good semantic understanding

#### Reranker Model
- **Model**: LightOn AI MonoQwen2-VL-v0.1
- **Type**: Vision-Language Model
- **Purpose**: Cross-encoder reranking
- **Scoring**: 0-1 relevance scale
- **Fallback**: Similarity-based if unavailable

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Service orchestration
- **uv**: Fast Python package management

## Scalability Considerations

### Current Implementation
- Single PostgreSQL instance
- In-process ML models
- Docker Compose deployment
- Suitable for: Development, small teams, proof-of-concept

### Production Scaling Options

1. **Database Scaling**
   - PostgreSQL replication (read replicas)
   - Connection pooling (PgBouncer)
   - Cloud PostgreSQL (AWS RDS, Azure DB)

2. **Model Serving**
   - Separate model inference service
   - GPU acceleration
   - Model caching
   - Batch prediction API

3. **API Scaling**
   - Load balancer
   - Multiple API instances
   - Redis for caching
   - Async task queue (Celery/RabbitMQ)

4. **Storage**
   - Object storage for uploaded files (S3)
   - CDN for static assets
   - Separate file processing service

## Performance Characteristics

### Vector Search (Stage 1)
- **Speed**: ~10-50ms for 10K chunks
- **Recall**: ~90-95% with IVFFlat
- **Scalability**: Linear with index size

### Reranking (Stage 2)
- **Speed**: ~100-500ms for 20 candidates
- **Accuracy**: High precision on top results
- **Bottleneck**: GPU/CPU for model inference

### End-to-End Query
- **Typical**: 200-800ms
- **Factors**: Candidate count, model size, hardware

## Security

### Current Implementation
- CORS enabled (development)
- No authentication (add as needed)
- Local file storage

### Production Recommendations
- Add authentication (JWT, OAuth)
- Rate limiting
- Input validation and sanitization
- HTTPS/TLS
- Secure file upload validation
- Environment variable encryption
- Network isolation

## Monitoring & Observability

### Recommended Additions
1. **Logging**: Structured logs (JSON)
2. **Metrics**: Prometheus + Grafana
3. **Tracing**: OpenTelemetry
4. **Health Checks**: Liveness/readiness probes
5. **Alerting**: Error rate, latency thresholds

## Extension Points

### Easy Customizations
1. **Different Embedding Models**: Change `EMBEDDING_MODEL` in config
2. **Custom Chunking**: Modify `TextSplitter` class
3. **New Document Types**: Add loader to `DocumentLoader`
4. **Alternative Rerankers**: Swap `Reranker` implementation
5. **LLM Integration**: Add answer generation layer

### Advanced Customizations
1. **Hybrid Search**: Combine vector + keyword search
2. **Multi-modal**: Add image/audio document support
3. **Conversational**: Add chat history tracking
4. **Fine-tuning**: Train custom embedding models
5. **Knowledge Graphs**: Add entity extraction and linking