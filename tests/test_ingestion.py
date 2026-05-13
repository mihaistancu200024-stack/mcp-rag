import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from mcp_rag.rag.ingestion import _compute_hash, _is_indexed, SUPPORTED_EXTENSIONS


def test_compute_hash_is_deterministic(tmp_path):
    f = tmp_path / "doc.txt"
    f.write_text("hello world")
    assert _compute_hash(f) == _compute_hash(f)


def test_compute_hash_differs_on_content(tmp_path):
    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    a.write_text("hello")
    b.write_text("world")
    assert _compute_hash(a) != _compute_hash(b)


def test_supported_extensions():
    assert ".pdf" in SUPPORTED_EXTENSIONS
    assert ".docx" in SUPPORTED_EXTENSIONS
    assert ".txt" in SUPPORTED_EXTENSIONS
    assert ".png" not in SUPPORTED_EXTENSIONS


def test_is_indexed_returns_false_when_no_collection():
    client = MagicMock()
    client.scroll.side_effect = Exception("collection not found")
    assert _is_indexed(client, "docs", "abc123") is False


def test_is_indexed_returns_true_when_hash_found():
    client = MagicMock()
    client.scroll.return_value = ([MagicMock()], None)
    assert _is_indexed(client, "docs", "abc123") is True


def test_is_indexed_returns_false_when_no_match():
    client = MagicMock()
    client.scroll.return_value = ([], None)
    assert _is_indexed(client, "docs", "abc123") is False


def test_ingest_missing_directory():
    from mcp_rag.rag.ingestion import ingest

    engine = MagicMock()
    result = ingest("/nonexistent/path/xyz", engine)
    assert result["indexed"] == 0
    assert result["skipped"] == 0
    assert "error" in result


def test_ingest_skips_already_indexed(tmp_path):
    from mcp_rag.rag.ingestion import ingest

    f = tmp_path / "doc.txt"
    f.write_text("some content")

    engine = MagicMock()
    engine.settings.qdrant_collection = "docs"
    engine.settings.chunk_size = 512
    engine.settings.chunk_overlap = 50
    engine.client.scroll.return_value = ([MagicMock()], None)  # already indexed

    result = ingest(str(tmp_path), engine)
    assert result["skipped"] == 1
    assert result["indexed"] == 0
    engine.index.insert_nodes.assert_not_called()
