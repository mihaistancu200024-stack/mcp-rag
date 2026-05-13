import pytest
from mcp_rag.settings import Settings


def test_defaults():
    s = Settings()
    assert s.qdrant_url == "http://localhost:6333"
    assert s.embed_provider == "fastembed"
    assert s.chunk_size == 1024
    assert s.chunk_overlap == 200
    assert s.default_top_k == 5


def test_override_via_env(monkeypatch):
    monkeypatch.setenv("QDRANT_URL", "http://remote:6333")
    monkeypatch.setenv("EMBED_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("CHUNK_SIZE", "512")

    s = Settings()
    assert s.qdrant_url == "http://remote:6333"
    assert s.embed_provider == "openai"
    assert s.openai_api_key == "sk-test"
    assert s.chunk_size == 512
