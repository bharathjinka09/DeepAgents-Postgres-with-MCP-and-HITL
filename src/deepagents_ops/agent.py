"""Factory for constructing the Deep Agent with FilesystemBackend, MCP tools, and HITL."""

from pathlib import Path
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_core.tools import BaseTool
from langgraph.checkpoint.base import BaseCheckpointSaver


def build_ops_deep_agent(
    *,
    workspace_dir: Path,
    mcp_tools: list[BaseTool],
    checkpointer: BaseCheckpointSaver,
    model: str = "google_genai:gemini-2.5-pro",
) -> Any:
    """Create a configured Deep Agent instance with sandboxed disk access and HITL gates."""
    workspace_dir.mkdir(parents=True, exist_ok=True)

    # virtual_mode=True sandboxes all file operations strictly inside workspace_dir
    fs_backend = FilesystemBackend(root_dir=workspace_dir, virtual_mode=True)

    return create_deep_agent(
        model=model,
        tools=mcp_tools,
        backend=fs_backend,
        checkpointer=checkpointer,
        interrupt_on={
            # Gate filesystem mutations with approve / edit / reject decisions
            "write_file": {"allowed_decisions": ["approve", "edit", "reject"]},
            "edit_file": {"allowed_decisions": ["approve", "edit", "reject"]},
            "delete_file": {"allowed_decisions": ["approve", "reject"]},
            # Gate sensitive MCP deployment actions (read-only tools execute freely)
            "deploy_config": {"allowed_decisions": ["approve", "reject"]},
        },
        system_prompt=(
            "You are a DevOps release assistant. Always inspect service status first, "
            "write clean YAML configuration files into the workspace, and deploy them "
            "using the provided operational tools."
        ),
    )
