# Deepagents Postgres with MCP and HITL

Starter repository demonstrating a production-oriented **Deep Agents** (`deepagents`) architecture wired with:

- **`FilesystemBackend` (`virtual_mode=True`)**: Anchors agent file operations (`read_file`, `write_file`, `edit_file`, `ls`, `grep`) to `./agent_workspace` while blocking directory traversal.
- **Model Context Protocol (`MCPAdapter`)**: Connects a FastMCP tool server (`ops_mcp_server.py`) over `stdio`.
- **PostgreSQL Checkpointing (`AsyncPostgresSaver`)**: Persists conversation and execution state across turns and process restarts via `thread_id`.
- **Human-in-the-Loop (`interrupt_on`)**: Pauses execution before sensitive filesystem writes and MCP deployments, resuming via `Command(resume={"decisions": [...]})`.

## Project Structure

```text
deepagents-postgres-mcp-hitl/
├── src/deepagents_ops/
│   ├── __init__.py
│   ├── agent.py            # create_deep_agent factory with HITL rules
│   ├── ops_mcp_server.py   # FastMCP stdio tool server
│   └── run.py              # Async CLI runner with batched HITL approval loop
├── tests/
│   └── test_mcp_server.py
├── agent_workspace/        # Sandboxed root directory for FilesystemBackend
├── docker-compose.yml      # Local PostgreSQL 16 service
├── pyproject.toml          # uv / PEP 621 dependencies
└── .env.example
```

## Quickstart

1. **Start PostgreSQL:**
   ```bash
   docker compose up -d
   ```

2. **Install dependencies with `uv`:**
   ```bash
   uv sync --extra dev
   ```

3. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your GOOGLE_API_KEY
   ```

4. **Run the agent:**
   ```bash
   uv run python -m deepagents_ops.run
   ```

5. **Run tests:**
   ```bash
   uv run pytest
   ```
