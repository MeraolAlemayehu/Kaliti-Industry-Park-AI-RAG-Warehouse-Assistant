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

    # Providers: "mock" (deterministic, offline) or "openai_compatible"
    llm_provider: str = "mock"
    embedding_provider: str = "mock"
    embedding_dim: int = 1024
    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model: str = ""
    embedding_model: str = ""

    @property
    def allowed_extension_set(self) -> set[str]:
        return {e.strip().lower() for e in self.allowed_extensions.split(",") if e.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()
