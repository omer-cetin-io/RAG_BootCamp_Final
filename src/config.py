"""Configuration management for RAG system"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings"""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="allow")

    # Database Configuration
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "rag_db"
    postgres_user: str = "rag_user"
    postgres_password: str = "rag_password"

    # Embedding Model Configuration
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384

    # Reranker Configuration
    reranker_model: str = "lightonai/MonoQwen2-VL-v0.1"
    huggingface_token: str | None = None

    # LLM Configuration (Optional)
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None

    # Retrieval Configuration
    top_k_retrieval: int = 20
    top_n_rerank: int = 5

    # Chunking Configuration
    chunk_size: int = 500
    chunk_overlap: int = 50

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Streamlit Configuration
    streamlit_port: int = 8501

    # File upload
    upload_dir: str = "uploads"
    max_upload_size_mb: int = 10

    @property
    def database_url(self) -> str:
        """Get database connection URL"""
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"


settings = Settings()