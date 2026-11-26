"""Unit tests for the local FastMCP operational tools."""

from deepagents_ops.ops_mcp_server import deploy_config, get_service_status


def test_get_service_status() -> None:
    output = get_service_status("billing-api")
    assert "billing-api" in output
    assert "healthy" in output


def test_deploy_config() -> None:
    output = deploy_config("billing-api", "/release.yaml")
    assert "billing-api" in output
    assert "/release.yaml" in output
