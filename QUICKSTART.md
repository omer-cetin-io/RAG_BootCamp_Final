# Quick Start Guide

## Prerequisites

1. **Docker Desktop** installed and running
2. **Hugging Face Account** with access token

## Setup (5 minutes)

### Step 1: Configure Environment

```bash
# Copy the example environment file
cp .env.example .env
```

Edit `.env` and add your Hugging Face token:
```env
HUGGINGFACE_TOKEN=hf_your_token_here
```

> **Note**: Get your token from https://huggingface.co/settings/tokens

### Step 2: Start the System

**On Windows:**
```bash
run.bat
```

**On Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

**Or manually:**
```bash
docker-compose up --build
```

### Step 3: Access the UI

Open your browser to: **http://localhost:8501**

## First Steps

### 1. Upload a Document

1. Navigate to "📤 Upload Documents"
2. Choose a PDF, TXT, or DOCX file
3. Click "Upload All"
4. Wait for processing to complete

### 2. Query Your Documents

1. Go to "📝 Query Documents"
2. Enter your question in the text area
3. Click "🔍 Search"
4. View the top-5 most relevant results

### 3. Manage Documents

1. Visit "📚 Manage Documents"
2. See all uploaded documents
3. View statistics (chunks, dates)
4. Delete documents if needed

### 4. View Analytics

1. Check "📊 Analytics"
2. See document metrics
3. View visualizations

## API Usage

Access API documentation at: **http://localhost:8000/docs**

### Example: Upload via API

```python
import requests

url = "http://localhost:8000/ingest"
files = {"file": open("document.pdf", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

### Example: Query via API

```python
import requests

url = "http://localhost:8000/query"
payload = {
    "query": "What is the main topic?",
    "top_k": 20,
    "top_n": 5
}
response = requests.post(url, json=payload)
print(response.json())
```

## Configuration Options

### Adjust Retrieval Settings

In the Streamlit UI sidebar:
- **Top-K Retrieval**: Number of candidates from vector search (5-50)
- **Top-N Rerank**: Number of final results after reranking (1-20)

### Modify System Settings

Edit `.env`:

```env
# More candidates for broader search
TOP_K_RETRIEVAL=30

# More final results
TOP_N_RERANK=10

# Larger chunks for more context
CHUNK_SIZE=1000
CHUNK_OVERLAP=100

# Different embedding model
EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2
EMBEDDING_DIMENSION=768
```

**Note**: After changing `.env`, restart services:
```bash
docker-compose restart
```

## Stopping the System

```bash
docker-compose down
```

## Troubleshooting

### Issue: "API is not responding"
**Solution**:
1. Check if Docker containers are running: `docker-compose ps`
2. View logs: `docker-compose logs api`
3. Restart: `docker-compose restart api`

### Issue: "Reranker model failed to load"
**Solution**:
1. Verify HUGGINGFACE_TOKEN is correct
2. Check you have internet connection
3. System will use fallback (similarity-based) ranking

### Issue: "Out of memory"
**Solution**:
1. Reduce TOP_K_RETRIEVAL in `.env`
2. Use smaller CHUNK_SIZE
3. Increase Docker memory limit in Docker Desktop settings

### Issue: Slow processing
**Solution**:
1. Use GPU if available (modify docker-compose.yml)
2. Reduce document size before upload
3. Adjust batch size in embedder

## Next Steps

1. **Integrate with LLM**: Add OpenAI/Anthropic API keys to `.env` for answer generation
2. **Custom Models**: Replace embedding model in configuration
3. **Scale**: Add more database replicas or use cloud PostgreSQL
4. **Monitoring**: Add logging and metrics collection

## Support

- Check [README.md](README.md) for full documentation
- View [docker-compose.yml](docker-compose.yml) for service configuration
- Inspect [src/config.py](src/config.py) for all settings