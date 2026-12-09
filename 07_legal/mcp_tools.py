"""Request-scoped MCP server and client. Tools cannot choose another principal."""

import json
import httpx
from mcp.server.fastmcp import FastMCP
from mcp.shared.memory import create_connected_server_and_client_session
from domain_api import domain_api
from telemetry import span


def server(owner):
    app = domain_api(owner)

    async def get(path):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://domain.internal"
        ) as client:
            response = await client.get(path)
            response.raise_for_status()
            return json.dumps(response.json())

    m = FastMCP("Workspace records")

    @m.tool()
    async def snapshot() -> str:
        """Read the current member's fictional record."""
        return await get("/snapshot")

    return m


async def call(owner, name, **args):
    with span("mcp." + name):
        async with create_connected_server_and_client_session(server(owner)) as client:
            result = await client.call_tool(name, args)
            if result.isError:
                raise RuntimeError("Retail tool failed")
            return json.loads(result.content[0].text)
