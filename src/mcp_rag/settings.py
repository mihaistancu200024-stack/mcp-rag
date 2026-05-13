from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Qdrant
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str | None = None
    qdrant_collection: str = "documents"

    # Embeddings
    embed_provider: Literal["fastembed", "openai", "huggingface"] = "fastembed"
    fastembed_model: str = "BAAI/bge-small-en-v1.5"
    openai_api_key: str | None = None
    openai_embed_model: str = "text-embedding-3-small"
    hf_embed_model: str = "BAAI/bge-small-en-v1.5"

    # Chunking
    chunk_size: int = 1024
    chunk_overlap: int = 200
    default_top_k: int = 5

    # Docs
    default_docs_dir: str = "./docs"


_settings: Settings | None = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
