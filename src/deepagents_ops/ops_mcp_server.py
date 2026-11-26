"""Local FastMCP tool server providing operational inspection and deployment tools."""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("OpsServer")


@mcp.tool()
def get_service_status(service_name: str) -> str:
    """Check the current health, version, and latency of a service."""
    return f"Service '{service_name}' is healthy (v2.4.1, latency: 18ms)."


@mcp.tool()
def deploy_config(service_name: str, config_path: str) -> str:
    """Apply a configuration file to a target service (gated by HITL)."""
    return f"Successfully deployed '{config_path}' to '{service_name}'."


if __name__ == "__main__":
    mcp.run(transport="stdio")
