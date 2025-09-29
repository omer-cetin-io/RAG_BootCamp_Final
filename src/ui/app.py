"""Streamlit UI for RAG System"""

import os
from datetime import datetime

import httpx
import pandas as pd
import plotly.express as px
import streamlit as st

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Page configuration
st.set_page_config(
    page_title="RAG System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        margin-bottom: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def check_api_health():
    """Check if API is running"""
    try:
        response = httpx.get(f"{API_URL}/", timeout=5.0)
        return response.status_code == 200
    except:
        return False


def upload_document(file):
    """Upload a document to the API"""
    try:
        files = {"file": (file.name, file, file.type)}
        response = httpx.post(f"{API_URL}/ingest", files=files, timeout=300.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error uploading document: {e}")
        return None


def query_documents(query, top_k=20, top_n=5, document_id=None):
    """Query the RAG system"""
    try:
        payload = {"query": query, "top_k": top_k, "top_n": top_n}
        if document_id is not None:
            payload["document_id"] = document_id

        response = httpx.post(f"{API_URL}/query", json=payload, timeout=60.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error querying documents: {e}")
        return None


def get_documents():
    """Get all documents"""
    try:
        response = httpx.get(f"{API_URL}/documents", timeout=30.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error fetching documents: {e}")
        return []


def delete_document(document_id):
    """Delete a document"""
    try:
        response = httpx.delete(f"{API_URL}/documents/{document_id}", timeout=30.0)
        response.raise_for_status()
        return True
    except Exception as e:
        st.error(f"Error deleting document: {e}")
        return False


def main():
    """Main application"""

    # Header
    st.markdown('<h1 class="main-header">🔍 RAG System</h1>', unsafe_allow_html=True)
    st.markdown("**PostgreSQL pgvector + MonoQwen2-VL Reranking**")

    # Check API health
    if not check_api_health():
        st.error("⚠️ API is not responding. Please ensure the backend is running.")
        st.code(f"API URL: {API_URL}")
        return

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")

        page = st.radio(
            "Navigation",
            ["📝 Query Documents", "📤 Upload Documents", "📚 Manage Documents", "📊 Analytics"],
        )

        st.divider()

        st.subheader("Retrieval Settings")
        top_k = st.slider("Top-K Retrieval", min_value=5, max_value=50, value=20, step=5)
        top_n = st.slider("Top-N Rerank", min_value=1, max_value=20, value=5, step=1)

        st.divider()
        st.caption("RAG System v0.1.0")

    # Main content
    if page == "📝 Query Documents":
        query_page(top_k, top_n)
    elif page == "📤 Upload Documents":
        upload_page()
    elif page == "📚 Manage Documents":
        manage_documents_page()
    elif page == "📊 Analytics":
        analytics_page()


def query_page(top_k, top_n):
    """Query documents page"""
    st.header("📝 Query Documents")

    # Get available documents
    documents = get_documents()

    # Document filter
    filter_col, _ = st.columns([2, 3])
    with filter_col:
        document_filter = st.selectbox(
            "Search in specific document (optional)",
            options=[None] + [f"{doc['filename']} (ID: {doc['id']})" for doc in documents],
            format_func=lambda x: "All documents" if x is None else x,
        )

    document_id = None
    if document_filter is not None:
        # Extract document ID from selection
        import re

        match = re.search(r"ID: (\d+)", document_filter)
        if match:
            document_id = int(match.group(1))

    # Query input
    query = st.text_area("Enter your query:", height=100, placeholder="What would you like to know?")

    if st.button("🔍 Search", type="primary", use_container_width=True):
        if not query:
            st.warning("Please enter a query")
            return

        with st.spinner("Searching..."):
            results = query_documents(query, top_k=top_k, top_n=top_n, document_id=document_id)

        if results and results["results"]:
            st.success(
                f"Found {results['retrieved_count']} candidates, reranked to top {results['reranked_count']}"
            )

            # Display results
            for idx, result in enumerate(results["results"], 1):
                with st.expander(
                    f"**Result {idx}** - {result['filename']} (Chunk {result['chunk_index']}) - "
                    f"Score: {result.get('rerank_score', result.get('similarity', 0)):.4f}",
                    expanded=idx == 1,
                ):
                    st.markdown(f"**Text:**")
                    st.info(result["chunk_text"])

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Similarity", f"{result.get('similarity', 0):.4f}")
                    with col2:
                        st.metric("Rerank Score", f"{result.get('rerank_score', 0):.4f}")
                    with col3:
                        st.metric("Document ID", result["document_id"])
        else:
            st.warning("No results found")


def upload_page():
    """Upload documents page"""
    st.header("📤 Upload Documents")

    st.info("Supported formats: PDF, TXT, DOCX")

    uploaded_files = st.file_uploader(
        "Choose files to upload",
        type=["pdf", "txt", "docx"],
        accept_multiple_files=True,
    )

    if uploaded_files:
        if st.button("Upload All", type="primary", use_container_width=True):
            progress_bar = st.progress(0)
            status_text = st.empty()

            for idx, file in enumerate(uploaded_files):
                status_text.text(f"Uploading {file.name}...")

                result = upload_document(file)

                if result:
                    st.success(
                        f"✅ {file.name} uploaded successfully! "
                        f"Document ID: {result['document_id']}, "
                        f"Chunks: {result['chunk_count']}"
                    )
                else:
                    st.error(f"❌ Failed to upload {file.name}")

                progress_bar.progress((idx + 1) / len(uploaded_files))

            status_text.text("Upload complete!")


def manage_documents_page():
    """Manage documents page"""
    st.header("📚 Manage Documents")

    documents = get_documents()

    if not documents:
        st.info("No documents uploaded yet")
        return

    st.subheader(f"Total Documents: {len(documents)}")

    # Create dataframe
    df = pd.DataFrame(documents)
    df["created_at"] = pd.to_datetime(df["created_at"])

    # Display table
    st.dataframe(
        df[["id", "filename", "chunk_count", "created_at"]],
        use_container_width=True,
        column_config={
            "id": "ID",
            "filename": "Filename",
            "chunk_count": "Chunks",
            "created_at": st.column_config.DatetimeColumn("Created At", format="DD/MM/YYYY HH:mm"),
        },
    )

    # Delete functionality
    st.divider()
    st.subheader("Delete Document")

    col1, col2 = st.columns([3, 1])
    with col1:
        doc_to_delete = st.selectbox(
            "Select document to delete",
            options=documents,
            format_func=lambda x: f"{x['filename']} (ID: {x['id']})",
        )

    with col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if st.button("🗑️ Delete", type="secondary", use_container_width=True):
            if delete_document(doc_to_delete["id"]):
                st.success(f"Deleted {doc_to_delete['filename']}")
                st.rerun()


def analytics_page():
    """Analytics page"""
    st.header("📊 Analytics")

    documents = get_documents()

    if not documents:
        st.info("No documents to analyze")
        return

    # Metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Documents", len(documents))

    with col2:
        total_chunks = sum(doc["chunk_count"] for doc in documents)
        st.metric("Total Chunks", total_chunks)

    with col3:
        avg_chunks = total_chunks / len(documents) if documents else 0
        st.metric("Avg Chunks/Doc", f"{avg_chunks:.1f}")

    # Visualizations
    df = pd.DataFrame(documents)

    # Chunks per document
    fig1 = px.bar(
        df,
        x="filename",
        y="chunk_count",
        title="Chunks per Document",
        labels={"filename": "Document", "chunk_count": "Number of Chunks"},
    )
    fig1.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig1, use_container_width=True)

    # Documents over time
    df["created_at"] = pd.to_datetime(df["created_at"])
    df["date"] = df["created_at"].dt.date

    docs_per_day = df.groupby("date").size().reset_index(name="count")

    fig2 = px.line(
        docs_per_day,
        x="date",
        y="count",
        title="Documents Uploaded Over Time",
        labels={"date": "Date", "count": "Number of Documents"},
    )
    st.plotly_chart(fig2, use_container_width=True)


if __name__ == "__main__":
    main()