import threading
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from loguru import logger
from qdrant_client import QdrantClient
from qdrant_client.models import FieldCondition, Filter, MatchValue

from mcp_rag.settings import Settings

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".csv", ".xlsx"}


def _compute_hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _is_indexed(client: QdrantClient, collection: str, file_hash: str) -> bool:
    """Return True if any chunk with this file_hash already exists in Qdrant."""
    try:
        points, _ = client.scroll(
            collection_name=collection,
            scroll_filter=Filter(
                must=[FieldCondition(key="metadata.file_hash", match=MatchValue(value=file_hash))]
            ),
            limit=1,
            with_payload=False,
            with_vectors=False,
        )
        return len(points) > 0
    except Exception:
        # Collection may not exist yet on first run
        return False


def ingest(directory: str, engine: "RagEngine") -> dict:  # type: ignore[name-defined]
    """
    Scan directory for supported files, skip already-indexed ones (by content hash),
    chunk and embed the rest, upsert into Qdrant.

    Returns {"indexed": N, "skipped": M, "failed": [...filenames]}.
    """
    from llama_index.core import SimpleDirectoryReader
    from llama_index.core.ingestion import IngestionPipeline
    from llama_index.core.node_parser import SentenceSplitter

    root = Path(directory).resolve()
    if not root.exists():
        return {"indexed": 0, "skipped": 0, "failed": [], "error": f"Directory not found: {root}"}

    files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS]
    logger.info(f"Found {len(files)} supported files in {root}")

    settings: Settings = engine.settings
    pipeline = IngestionPipeline(
        transformations=[
            SentenceSplitter(
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap,
            )
        ]
    )

    indexed, skipped, failed = 0, 0, []

    for path in files:
        try:
            file_hash = _compute_hash(path)

            if _is_indexed(engine.client, settings.qdrant_collection, file_hash):
                logger.debug(f"Skipping already-indexed file: {path.name}")
                skipped += 1
                continue

            documents = SimpleDirectoryReader(input_files=[str(path)]).load_data()
            nodes = pipeline.run(documents=documents)

            now = datetime.now(timezone.utc).isoformat()
            for i, node in enumerate(nodes):
                node.metadata.update(
                    {
                        "file_name": path.name,
                        "file_hash": file_hash,
                        "file_type": path.suffix.lower(),
                        "file_size_kb": round(path.stat().st_size / 1024, 2),
                        "ingest_time": now,
                        "chunk_index": i,
                        "total_chunks": len(nodes),
                    }
                )

            engine.index.insert_nodes(nodes)
            logger.info(f"Indexed {path.name} → {len(nodes)} chunks")
            indexed += 1

        except Exception as exc:
            logger.exception(f"Failed to index {path.name}: {exc}")
            failed.append(path.name)

    return {"indexed": indexed, "skipped": skipped, "failed": failed}
