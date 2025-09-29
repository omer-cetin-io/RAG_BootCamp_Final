# RAG System with PostgreSQL pgvector & MonoQwen2-VL Reranking

A production-ready Retrieval-Augmented Generation (RAG) system built with PostgreSQL pgvector for vector search and LightOn AI's MonoQwen2-VL for intelligent reranking.

## 🌟 Features

- **Document Ingestion**: Support for PDF, TXT, and DOCX files
- **Vector Search**: Fast similarity search using PostgreSQL pgvector with IVFFlat indexing
- **Intelligent Reranking**: Advanced reranking using LightOn AI's MonoQwen2-VL vision-language model
- **REST API**: FastAPI backend with comprehensive endpoints
- **Interactive UI**: Beautiful Streamlit interface for document management and querying
- **Docker Support**: Fully containerized with Docker Compose
- **Modern Python**: Built with Python 3.10+, using uv for fast dependency management

## 🏗️ Architecture

```
┌─────────────┐
│  Streamlit  │ ← Interactive Web UI
│     UI      │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   FastAPI   │ ← REST API
│   Backend   │
└──────┬──────┘
       │
       ├──────────────┐
       ▼              ▼
┌─────────────┐  ┌─────────────┐
│  PostgreSQL │  │  Embedding  │
│  + pgvector │  │    Model    │
└─────────────┘  └─────────────┘
       │              │
       ▼              ▼
┌──────────────────────────────┐
│     Retrieval Pipeline       │
│  1. Vector Similarity (Top-K)│
│  2. MonoQwen2-VL Reranking   │
└──────────────────────────────┘
```

## 📋 Prerequisites

- Docker & Docker Compose
- Python 3.10+ (for local development)
- uv package manager (automatically installed in Docker)

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone <repository-url>
cd RAG_BootCamp_Final
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your configuration:
- `HUGGINGFACE_TOKEN`: Your Hugging Face token for accessing MonoQwen2-VL
- Database credentials (optional, defaults are provided)
- API keys for LLM providers (optional)

### 3. Start the system

```bash
docker-compose up --build
```

This will start:
- PostgreSQL with pgvector on port 5432
- FastAPI backend on port 8000
- Streamlit UI on port 8501

### 4. Access the UI

Open your browser and navigate to:
```
http://localhost:8501
```

## 📚 API Documentation

Once the backend is running, access the interactive API documentation at:
```
http://localhost:8000/docs
```

### Key Endpoints

- `POST /ingest` - Upload and process documents
- `POST /query` - Query the RAG system
- `GET /documents` - List all documents
- `DELETE /documents/{id}` - Delete a document
- `GET /documents/{id}/chunks` - Get document chunks

## 🔧 Configuration

Key configuration options in `.env`:

```env
# Embedding Model
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIMENSION=384

# Reranker
RERANKER_MODEL=lightonai/MonoQwen2-VL-v0.1
HUGGINGFACE_TOKEN=your_token_here

# Retrieval Settings
TOP_K_RETRIEVAL=20    # Initial candidates from vector search
TOP_N_RERANK=5        # Final results after reranking

# Chunking
CHUNK_SIZE=500
CHUNK_OVERLAP=50
```

## 💻 Local Development

### Install dependencies using uv

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install project dependencies
uv pip install -e .
```

### Run services locally

**Start PostgreSQL:**
```bash
docker-compose up postgres
```

**Run FastAPI backend:**
```bash
uvicorn src.api.app:app --reload --port 8000
```

**Run Streamlit UI:**
```bash
streamlit run src/ui/app.py --server.port 8501
```

## 📊 How It Works

### 1. Document Ingestion
- Documents are uploaded via the UI or API
- Text is extracted based on file type (PDF/TXT/DOCX)
- Content is split into chunks with configurable size and overlap
- Embeddings are generated using sentence-transformers
- Chunks and embeddings are stored in PostgreSQL

### 2. Retrieval Pipeline
- User query is embedded using the same model
- Vector similarity search retrieves top-K candidates (~20)
- MonoQwen2-VL reranks candidates based on relevance
- Top-N results (~5) are returned

### 3. Reranking with MonoQwen2-VL
- Vision-language model analyzes query-document pairs
- Scores relevance on 0-1 scale
- Prioritizes most relevant chunks
- Falls back to similarity scores if model unavailable

## 🗂️ Project Structure

```
RAG_BootCamp_Final/
├── src/
│   ├── api/              # FastAPI application
│   ├── database/         # PostgreSQL & pgvector
│   ├── ingestion/        # Document loading & processing
│   ├── retrieval/        # Retrieval & reranking
│   ├── ui/               # Streamlit interface
│   └── utils/            # Utilities
├── docker-compose.yml    # Docker orchestration
├── Dockerfile            # API container
├── Dockerfile.streamlit  # UI container
├── init.sql              # Database schema
├── pyproject.toml        # Python dependencies
└── .env.example          # Configuration template
```

## 🎯 Use Cases

- **Document Q&A**: Query large document collections
- **Knowledge Base**: Build searchable knowledge repositories
- **Research Assistant**: Find relevant information in academic papers
- **Customer Support**: Search product documentation
- **Legal/Compliance**: Query legal documents and contracts

## 🛠️ Tech Stack

- **Database**: PostgreSQL 15+ with pgvector extension
- **Backend**: FastAPI, Python 3.10+
- **UI**: Streamlit
- **Embeddings**: sentence-transformers
- **Reranker**: LightOn AI MonoQwen2-VL-v0.1
- **Package Manager**: uv
- **Containerization**: Docker & Docker Compose

## 📝 License

This project is part of the AI LLM Bootcamp Final Project.

## 🙏 Acknowledgments

- LightOn AI for MonoQwen2-VL model
- pgvector for PostgreSQL vector support
- Sentence Transformers for embeddings
- FastAPI and Streamlit communities

## 🐛 Troubleshooting

**Issue**: Reranker model fails to load
- **Solution**: Ensure HUGGINGFACE_TOKEN is set correctly. System will fall back to similarity-based ranking.

**Issue**: Out of memory errors
- **Solution**: Reduce batch size or use smaller embedding model

**Issue**: Slow queries
- **Solution**: Adjust TOP_K_RETRIEVAL to retrieve fewer candidates

## 📧 Support

For issues and questions, please open an issue on the repository.