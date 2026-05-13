FROM python:3.12-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependency files first for layer caching
COPY pyproject.toml .
COPY .env.example .env

# Install dependencies (no dev deps in prod)
RUN uv sync --no-dev

# Copy source
COPY src/ src/
COPY docs/ docs/

EXPOSE 8000

CMD ["uv", "run", "mcp-rag-http"]
