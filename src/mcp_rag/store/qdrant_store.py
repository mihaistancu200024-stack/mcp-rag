from qdrant_client import QdrantClient
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.core import StorageContext

from mcp_rag.settings import Settings


def build_storage_context(settings: Settings) -> tuple[QdrantClient, StorageContext]:
    """Create a sync Qdrant client, vector store, and LlamaIndex StorageContext."""
    client = QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key or None,
    )
    vector_store = QdrantVectorStore(
        collection_name=settings.qdrant_collection,
        client=client,
    )
    storage_ctx = StorageContext.from_defaults(vector_store=vector_store)
    return client, storage_ctx
