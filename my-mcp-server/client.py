"""Version-aware HTTP client for the personal log MCP server."""

from __future__ import annotations

import asyncio
import json
import os

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8086/mcp")


async def main() -> None:
    token = os.getenv("MCP_AUTH_TOKEN")
    if not token:
        raise RuntimeError("MCP_AUTH_TOKEN is required")

    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {token}"}
    ) as http_client:
        async with streamable_http_client(
            SERVER_URL, http_client=http_client
        ) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                resource = await session.read_resource("server://info")
                metadata = json.loads(resource.contents[0].text)
                tools = {tool.name for tool in (await session.list_tools()).tools}

                print(f"Server: {metadata['name']} v{metadata['version']}")
                if "search_logs_v2" in tools:
                    result = await session.call_tool(
                        "search_logs_v2",
                        {"keyword": "ERROR", "filename": "app.log", "limit": 5},
                    )
                    print("Selected tool: search_logs_v2")
                else:
                    result = await session.call_tool(
                        "search_logs",
                        {"keyword": "ERROR", "filename": "app.log"},
                    )
                    print("Selected tool: search_logs (v1 fallback)")
                print(result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
