FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --create-home app
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

USER app
ENV MCP_TRANSPORT=http MCP_PORT=8080 KNOWLEDGE_PACK_DIR=/knowledge-pack
EXPOSE 8080
CMD ["python", "-m", "claimpilot_mcp.claims_server"]
