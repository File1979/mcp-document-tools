import asyncio

from main import mcp


def registered_tool_names() -> list[str]:
    """Names of the tools the MCP server actually exposes to clients."""
    return [tool.name for tool in asyncio.run(mcp.list_tools())]


class TestRegisteredTools:
    def test_add_is_registered(self):
        """The math tool stays exposed."""
        assert "add" in registered_tool_names()

    def test_document_path_to_markdown_is_registered(self):
        """Implementing the tool is not enough; it must be registered in main.py."""
        assert "document_path_to_markdown" in registered_tool_names()
