"""Configuration for Evidentia AI API."""

import os
from typing import Optional, List


class Settings:
    """Application settings loaded from environment variables."""
    
    # API Settings
    api_title: str = os.getenv("API_TITLE", "Evidentia AI - Decision Support System")
    api_version: str = os.getenv("API_VERSION", "1.0.0")
    api_description: str = os.getenv(
        "API_DESCRIPTION",
        "Evidence-based intelligence platform powered by RAG"
    )
    
    # Server Settings
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))
    reload: bool = os.getenv("RELOAD", "false").lower() == "true"
    
    # CORS Settings
    cors_origins: List[str] = os.getenv("CORS_ORIGINS", "*").split(",")
    cors_allow_credentials: bool = os.getenv("CORS_ALLOW_CREDENTIALS", "true").lower() == "true"
    cors_allow_methods: List[str] = os.getenv("CORS_ALLOW_METHODS", "*").split(",")
    cors_allow_headers: List[str] = os.getenv("CORS_ALLOW_HEADERS", "*").split(",")
    
    # Qdrant Settings
    qdrant_host: str = os.getenv("QDRANT_HOST", "localhost")
    qdrant_port: int = int(os.getenv("QDRANT_PORT", "6333"))
    qdrant_collection_name: str = os.getenv("QDRANT_COLLECTION_NAME", "evidentia_documents")
    
    # Embedding Settings (OpenAI for embeddings - Groq doesn't support embeddings)
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    embedding_dimensions: int = int(os.getenv("EMBEDDING_DIMENSIONS", "1536"))
    
    # Groq Settings (for LLM - not used for embeddings)
    groq_api_key: Optional[str] = os.getenv("GROQ_API_KEYS")
    groq_model: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    
    # Anthropic Settings
    anthropic_api_key: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
    anthropic_model: str = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
    
    # Document Settings
    documents_dir: str = os.getenv("DOCUMENTS_DIR", "data/documents")
    max_file_size: int = int(os.getenv("MAX_FILE_SIZE", str(50 * 1024 * 1024)))  # 50 MB
    allowed_file_types: List[str] = os.getenv(
        "ALLOWED_FILE_TYPES",
        ".pdf,.docx,.html,.txt,.htm"
    ).split(",")
    
    # RAG Settings
    default_top_k: int = int(os.getenv("DEFAULT_TOP_K", "20"))
    default_max_sources: int = int(os.getenv("DEFAULT_MAX_SOURCES", "5"))
    default_confidence_threshold: float = float(os.getenv("DEFAULT_CONFIDENCE_THRESHOLD", "0.7"))
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "500"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "50"))
    
    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: Optional[str] = os.getenv("LOG_FILE", "logs/evidentia_api.log")


# Global settings instance
settings = Settings()

