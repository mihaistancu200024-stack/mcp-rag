"""
MCP server entry point.

Transports:
  stdio  — for Claude Desktop (default, via `uv run mcp-rag`)
  http   — for development / HTTP clients (via `uv run mcp-rag-http`)
"""

import sys
from typing import Annotated

import anyio
from fastmcp import FastMCP
from loguru import logger

from mcp_rag.rag.engine import get_engine
from mcp_rag.rag.ingestion import ingest
from mcp_rag.settings import get_settings

# ── Server ─────────────────────────────────────────────────────────────────

mcp = FastMCP(
    name="llamaindex-qdrant-rag",
    instructions=(
        "RAG server over local documents. "
        "Call ingest_documents first to index your files, "
        "then use search to retrieve relevant passages."
    ),
)

# ── Tools ──────────────────────────────────────────────────────────────────


@mcp.tool(
    description=(
        "Index all supported documents in a directory into the Qdrant vector store. "
        "Supported formats: PDF, DOCX, TXT, MD, CSV, XLSX. "
        "Already-indexed files (detected by content hash) are skipped automatically."
    )
)
async def ingest_documents(
    directory: Annotated[str, "Path to the directory containing documents"] = "./docs",
) -> dict:
    engine = get_engine()
    logger.info(f"ingest_documents called: directory={directory}")
    result = await anyio.to_thread.run_sync(lambda: ingest(directory, engine))
    logger.info(f"ingest_documents result: {result}")
    return result


@mcp.tool(
    description=(
        "Semantically search the indexed documents and return the most relevant passages. "
        "Returns raw text chunks with similarity scores — the calling LLM synthesises the answer."
    )
)
async def search(
    query: Annotated[str, "Natural language question or search query"],
    top_k: Annotated[int, "Number of results to return (1–20)"] = 5,
) -> list[dict]:
    engine = get_engine()
    logger.debug(f"search called: query={query!r}, top_k={top_k}")
    results = await anyio.to_thread.run_sync(lambda: engine.retrieve(query, top_k=top_k))
    if not results:
        return [{"info": "No results found. Make sure documents have been indexed via ingest_documents."}]
    return results


@mcp.tool(
    description="List all source files currently indexed in the vector store."
)
async def list_documents() -> list[dict]:
    engine = get_engine()
    docs = await anyio.to_thread.run_sync(engine.list_indexed_documents)
    if not docs:
        return [{"info": "No documents indexed yet. Use ingest_documents to add files."}]
    return docs


# ── Entry points ───────────────────────────────────────────────────────────


def run_stdio() -> None:
    """Stdio transport — used by Claude Desktop."""
    mcp.run(transport="stdio")


def run_http() -> None:
    """HTTP transport with REST API + React client static serving."""
    import uvicorn
    from mcp_rag.api import create_app

    logger.info("Starting HTTP server on http://0.0.0.0:8000")
    logger.info("  MCP endpoint : http://localhost:8000/mcp")
    logger.info("  REST API     : http://localhost:8000/api/*")
    logger.info("  OpenAPI docs : http://localhost:8000/docs")
    app = create_app(mcp)
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    if "--http" in sys.argv:
        run_http()
    else:
        run_stdio()
