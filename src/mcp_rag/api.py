"""
FastAPI app that wraps the MCP server and exposes a REST API for the React client.

Endpoints:
  GET  /api/documents      — list indexed source files
  POST /api/search         — semantic search
  POST /api/ingest         — trigger document ingestion
  /mcp/*                   — MCP protocol passthrough (stdio clients, Claude Desktop)
  /                        — serves the built React client (client/dist/) if present
"""

import os
from pathlib import Path

import anyio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from mcp_rag.rag.engine import get_engine
from mcp_rag.rag.ingestion import ingest as _ingest


# ── Request/response models ────────────────────────────────────────────────


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class IngestRequest(BaseModel):
    directory: str = "./docs"


# ── App factory ────────────────────────────────────────────────────────────


def create_app(mcp_server) -> FastAPI:
    app = FastAPI(title="llamaindex-qdrant-mcp", docs_url="/docs", redoc_url=None)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://localhost:3000"],
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    # MCP protocol endpoint (used by Claude Desktop HTTP transport and MCP clients)
    mcp_asgi = mcp_server.http_app(path="/mcp")
    app.mount("/mcp", mcp_asgi)

    # ── REST endpoints ─────────────────────────────────────────────────────

    @app.get("/api/documents", summary="List indexed source files")
    async def api_list_documents() -> list[dict]:
        engine = get_engine()
        return await anyio.to_thread.run_sync(engine.list_indexed_documents)

    @app.post("/api/search", summary="Semantic search over indexed documents")
    async def api_search(req: SearchRequest) -> list[dict]:
        engine = get_engine()
        return await anyio.to_thread.run_sync(lambda: engine.retrieve(req.query, req.top_k))

    @app.post("/api/ingest", summary="Index documents from a directory")
    async def api_ingest(req: IngestRequest) -> dict:
        engine = get_engine()
        return await anyio.to_thread.run_sync(lambda: _ingest(req.directory, engine))

    # ── Static client (served after `npm run build`) ───────────────────────
    _client_dist = Path(__file__).parents[3] / "client" / "dist"
    if _client_dist.exists():
        app.mount("/", StaticFiles(directory=str(_client_dist), html=True), name="static")

    return app
