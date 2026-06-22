"""Application configuration loaded from environment variables."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Kaliti Industry Park AI RAG Warehouse Assistant"
    environment: str = "development"
    database_url: str = "sqlite:///./kaliti.db"
    jwt_secret: str = "dev-only-change-me"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60
    upload_dir: str = "./storage/uploads"
    max_upload_mb: int = 20
    allowed_extensions: str = "pdf,docx,txt,csv"

    # Chunking / retrieval
    chunk_size: int = 800
    chunk_overlap: int = 120
    top_k: int = 5
    min_relevance: float = 0.05
