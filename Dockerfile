FROM python:3.12-alpine

LABEL org.opencontainers.image.source="https://github.com/Edge-Ivaikin-Group/founder-engineering-skills"
LABEL org.opencontainers.image.description="Read-only MCP server for Kelly-safe decisions, CRT/CLD/STPA RCA validation, and founder skills."
LABEL org.opencontainers.image.licenses="Apache-2.0"
LABEL io.modelcontextprotocol.server.name="io.github.Edge-Ivaikin-Group/founder-engineering-skills"

WORKDIR /app
COPY LICENSE NOTICE CITATION.cff mcp_server.py ./
COPY skills ./skills

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

USER nobody
ENTRYPOINT ["python3", "/app/mcp_server.py"]
