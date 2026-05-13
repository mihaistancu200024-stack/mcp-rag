# mcp-rag

MCP server for RAG over local documents — LlamaIndex + Qdrant + FastMCP. Drop in PDFs and query via Claude Desktop.

**Stack:** FastMCP 3.x · LlamaIndex 0.11+ · Qdrant · FastEmbed (`BAAI/bge-small-en-v1.5`) · Python 3.12+ · uv · React 18 + Fluent UI v9

---

## Tools

| Tool | Description |
|------|-------------|
| `ingest_documents(directory)` | Index all supported files in a folder. Already-indexed files are skipped (SHA-256 dedup). |
| `search(query, top_k=5)` | Semantic similarity search over indexed chunks. Returns raw passages with scores. |
| `list_documents()` | List all source files currently in the vector store. |

Supported file formats: **PDF, DOCX, TXT, MD, CSV, XLSX**

---

## React Client (Fluent UI)

A browser UI for searching and ingesting documents — two-panel layout with a documents sidebar and a search area.

### Run the client (development)

```bash
# Terminal 1 — Python server (REST API + MCP)
uv run mcp-rag-http

# Terminal 2 — React dev server (proxies /api to :8000)
cd client
npm install
npm run dev
# Open http://localhost:5173
```

### Build for production (served by Python)

```bash
cd client && npm run build
# dist/ is served automatically by uv run mcp-rag-http at http://localhost:8000
```

---

## Quick Start (MCP / Claude Desktop)

### 1. Start Qdrant

```bash
docker compose up -d
# Web UI at http://localhost:6333/dashboard
```

### 2. Install dependencies

```bash
# Install uv first if you don't have it: https://docs.astral.sh/uv/
uv sync
```

### 3. Configure

```bash
cp .env.example .env
# Edit .env if you want to change anything (defaults work out of the box)
```

### 4. Test with the FastMCP inspector

```bash
fastmcp dev src/mcp_rag/server.py
```

This opens an interactive UI where you can call tools directly. Try:
1. `ingest_documents` with `directory = "./docs"` (after dropping a PDF in `docs/`)
2. `search` with your question
3. `list_documents` to see what's indexed

### 5. Connect to Claude Desktop

Add this to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "local-rag": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/to/mcp-rag", "run", "mcp-rag"],
      "env": {
        "QDRANT_URL": "http://localhost:6333"
      }
    }
  }
}
```

Restart Claude Desktop, then in a conversation:
> "Ingest the documents in ./docs and then answer: what is this document about?"

---

## Configuration

All settings are environment variables (copy `.env.example` → `.env`):

| Variable | Default | Description |
|----------|---------|-------------|
| `QDRANT_URL` | `http://localhost:6333` | Qdrant server URL |
| `QDRANT_COLLECTION` | `documents` | Collection name |
| `EMBED_PROVIDER` | `fastembed` | `fastembed` \| `openai` \| `huggingface` |
| `FASTEMBED_MODEL` | `BAAI/bge-small-en-v1.5` | Model for fastembed |
| `OPENAI_API_KEY` | — | Required when `EMBED_PROVIDER=openai` |
| `OPENAI_EMBED_MODEL` | `text-embedding-3-small` | OpenAI embedding model |
| `CHUNK_SIZE` | `1024` | Tokens per chunk |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks |
| `DEFAULT_TOP_K` | `5` | Default search results count |

### Switch to OpenAI embeddings

```env
EMBED_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_EMBED_MODEL=text-embedding-3-small
```

> **Note:** Changing the embedding provider after indexing requires re-indexing all documents (vectors have different dimensions).

---

## HTTP transport (development)

```bash
uv run mcp-rag-http
# Server at http://localhost:8000/mcp
```

Or via Python:

```bash
uv run python -m mcp_rag.server --http
```

---

## Running tests

```bash
uv run pytest
```

---

## Project structure

```
src/mcp_rag/
├── server.py          # FastMCP server, tool definitions, entry points
├── settings.py        # Pydantic Settings (env-var config)
├── rag/
│   ├── engine.py      # RagEngine — LlamaIndex index + retriever (singleton)
│   ├── ingestion.py   # File discovery, SHA-256 dedup, chunking, upsert
│   └── embeddings.py  # Embedding model factory (fastembed / openai / hf)
└── store/
    └── qdrant_store.py  # Qdrant client + LlamaIndex StorageContext wiring
```

---

## Swap components

This project is designed to be a starting point. Common swaps:

- **Vector store**: Replace `store/qdrant_store.py` with a Chroma, Pinecone, or Weaviate adapter
- **Embeddings**: Change `EMBED_PROVIDER` in `.env`
- **Document sources**: Extend `ingestion.py` to pull from S3, SharePoint, or a database
- **Add LLM synthesis**: Set `LISettings.llm` in `engine.py` and switch to `index.as_query_engine()`

---

## Deploy

The included `Dockerfile` runs the HTTP server. To deploy alongside Qdrant:

```bash
# Add to docker-compose.yml:
services:
  mcp-server:
    build: .
    ports: ["8000:8000"]
    depends_on:
      qdrant:
        condition: service_healthy
    env_file: .env
    volumes:
      - ./docs:/app/docs
```

---

## License

MIT
