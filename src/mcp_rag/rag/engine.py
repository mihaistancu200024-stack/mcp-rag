import threading

from loguru import logger
from llama_index.core import Settings as LISettings, VectorStoreIndex
from qdrant_client import QdrantClient

from mcp_rag.rag.embeddings import get_embed_model
from mcp_rag.settings import Settings, get_settings
from mcp_rag.store.qdrant_store import build_storage_context


class RagEngine:
    """Holds the LlamaIndex index, retriever, and Qdrant client.

    Created once as a module-level singleton via get_engine().
    All methods are synchronous; callers use anyio.to_thread.run_sync where needed.
    """

    def __init__(
        self,
        client: QdrantClient,
        index: VectorStoreIndex,
        settings: Settings,
    ) -> None:
        self.client = client
        self.index = index
        self.settings = settings
        self.retriever = index.as_retriever(similarity_top_k=settings.default_top_k)

    @classmethod
    def create(cls, settings: Settings) -> "RagEngine":
        logger.info(f"Initialising RagEngine (embed={settings.embed_provider}, qdrant={settings.qdrant_url})")

        LISettings.embed_model = get_embed_model(settings)
        LISettings.llm = None  # retrieve-only; no LLM key required

        client, storage_ctx = build_storage_context(settings)

        index = VectorStoreIndex.from_vector_store(
            storage_ctx.vector_store,
            storage_context=storage_ctx,
        )
        return cls(client=client, index=index, settings=settings)

    def retrieve(self, query: str, top_k: int | None = None) -> list[dict]:
        """Run a similarity search and return serialisable results."""
        if top_k and top_k != self.settings.default_top_k:
            retriever = self.index.as_retriever(similarity_top_k=top_k)
        else:
            retriever = self.retriever

        try:
            nodes = retriever.retrieve(query)
        except Exception as exc:
            logger.warning(f"Retrieval failed (no documents indexed yet?): {exc}")
            return []

        return [
            {
                "text": node.get_content(),
                "score": round(node.score or 0.0, 4),
                "metadata": node.metadata,
            }
            for node in nodes
        ]

    def list_indexed_documents(self) -> list[dict]:
        """Return one entry per unique source file currently in Qdrant."""
        seen_hashes: set[str] = set()
        documents: list[dict] = []
        offset = None

        try:
            while True:
                points, offset = self.client.scroll(
                    collection_name=self.settings.qdrant_collection,
                    limit=100,
                    offset=offset,
                    with_payload=True,
                    with_vectors=False,
                )
                for point in points:
                    payload = point.payload or {}
                    meta = payload.get("metadata", {})
                    file_hash = meta.get("file_hash", "")
                    if file_hash and file_hash not in seen_hashes:
                        seen_hashes.add(file_hash)
                        documents.append(
                            {
                                "file_name": meta.get("file_name", "unknown"),
                                "file_type": meta.get("file_type", ""),
                                "file_size_kb": meta.get("file_size_kb", 0),
                                "ingest_time": meta.get("ingest_time", ""),
                            }
                        )
                if offset is None:
                    break
        except Exception as exc:
            logger.warning(f"Could not list documents (collection may be empty): {exc}")

        return documents


# ── Module-level singleton ──────────────────────────────────────────────────

_engine: RagEngine | None = None
_lock = threading.Lock()


def get_engine() -> RagEngine:
    global _engine
    if _engine is None:
        with _lock:
            if _engine is None:
                _engine = RagEngine.create(get_settings())
    return _engine
