"""Integration checks for auth, tools, resource metadata and compatibility."""

from __future__ import annotations

import asyncio
import json
import os

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8086/mcp")


async def assert_rejected(token: str | None) -> None:
    headers = {"Accept": "application/json, text/event-stream"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    async with httpx.AsyncClient() as client:
        response = await client.get(SERVER_URL, headers=headers)
    assert response.status_code in (401, 403), response.status_code


async def assert_authorized(token: str) -> None:
    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {token}"}
    ) as http_client:
        async with streamable_http_client(
            SERVER_URL, http_client=http_client
        ) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = {tool.name for tool in (await session.list_tools()).tools}
                assert {"search_logs", "search_logs_v2", "get_recent_errors"} <= tools

                v1 = await session.call_tool("search_logs", {"keyword": "ERROR"})
                assert "Database connection timeout" in v1.content[0].text

                v2 = await session.call_tool(
                    "search_logs_v2", {"keyword": "ERROR", "limit": 2}
                )
                v2_data = json.loads(v2.content[0].text)
                assert v2_data["api_version"] == "2.0"
                assert v2_data["returned_matches"] == 2

                resource = await session.read_resource("server://info")
                metadata = json.loads(resource.contents[0].text)
                assert metadata["version"] == "2.0.0"
                assert metadata["tools"]["search_logs"]["deprecated"] is True
                assert metadata["tools"]["search_logs"]["replacement"] == "search_logs_v2"


async def main() -> None:
    token = os.getenv("MCP_AUTH_TOKEN")
    if not token:
        raise RuntimeError("MCP_AUTH_TOKEN is required")
    await assert_rejected(None)
    print("PASS: missing token rejected")
    await assert_rejected("wrong-token")
    print("PASS: wrong token rejected")
    await assert_authorized(token)
    print("PASS: valid token, v1, v2 and server://info")


if __name__ == "__main__":
    asyncio.run(main())
