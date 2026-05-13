from llama_index.core.embeddings import BaseEmbedding
from mcp_rag.settings import Settings


def get_embed_model(settings: Settings) -> BaseEmbedding:
    """Return the embedding model configured by EMBED_PROVIDER."""
    if settings.embed_provider == "openai":
        from llama_index.embeddings.openai import OpenAIEmbedding

        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY must be set when EMBED_PROVIDER=openai")
        return OpenAIEmbedding(
            api_key=settings.openai_api_key,
            model=settings.openai_embed_model,
        )

    if settings.embed_provider == "huggingface":
        from llama_index.embeddings.huggingface import HuggingFaceEmbedding

        return HuggingFaceEmbedding(model_name=settings.hf_embed_model)

    # Default: fastembed (no API key required, model downloaded on first use)
    from llama_index.embeddings.fastembed import FastEmbedEmbedding

    return FastEmbedEmbedding(model_name=settings.fastembed_model)
