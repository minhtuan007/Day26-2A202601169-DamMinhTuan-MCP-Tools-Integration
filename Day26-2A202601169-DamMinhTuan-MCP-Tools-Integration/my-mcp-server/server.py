"""Personal MCP server for searching application logs.

Run with stdio for Codex:
    uv run python server.py --transport stdio

Run with authenticated Streamable HTTP:
    uv run --env-file .env python server.py --transport http
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer

SERVER_VERSION = "2.0.0"
DATA_DIR = (Path(__file__).parent / "data").resolve()


class StaticTokenVerifier(TokenVerifier):
    """Validate one bearer token supplied through MCP_AUTH_TOKEN."""

    def __init__(self, expected_token: str) -> None:
        self.expected_token = expected_token

    async def verify_token(self, token: str) -> AccessToken | None:
        if not self.expected_token or token != self.expected_token:
            return None
        return AccessToken(
            token=token,
            client_id="log-client",
            scopes=["logs:read"],
        )


def resolve_log_file(filename: str) -> Path:
    """Resolve a log file while preventing access outside the data directory."""
    path = (DATA_DIR / filename).resolve()
    if DATA_DIR not in path.parents or path.suffix.lower() != ".log":
        raise ValueError("filename must reference a .log file inside the data directory")
    if not path.is_file():
        raise FileNotFoundError(f"log file not found: {filename}")
    return path


def read_matching_lines(filename: str, keyword: str) -> list[dict[str, Any]]:
    """Return parsed matching lines from a real UTF-8 log file."""
    matches: list[dict[str, Any]] = []
    with resolve_log_file(filename).open(encoding="utf-8") as log_file:
        for line_number, raw_line in enumerate(log_file, start=1):
            line = raw_line.rstrip("\n")
            if keyword.casefold() in line.casefold():
                parts = line.split(" ", 3)
                matches.append(
                    {
                        "line_number": line_number,
                        "timestamp": " ".join(parts[:2]) if len(parts) >= 2 else None,
                        "level": parts[2] if len(parts) >= 3 else None,
                        "message": parts[3] if len(parts) >= 4 else line,
                        "raw": line,
                    }
                )
    return matches


def build_server(auth_token: str | None = None, port: int = 8086) -> MCPServer:
    """Build the same tool server for stdio or authenticated HTTP."""
    kwargs: dict[str, Any] = {
        "instructions": (
            "Log Analysis MCP Server v2.0.0. Use search_logs_v2 when available; "
            "search_logs remains available for legacy clients."
        )
    }
    if auth_token is not None:
        kwargs.update(
            auth=AuthSettings(
                issuer_url=f"http://localhost:{port}",
                resource_server_url=f"http://localhost:{port}",
            ),
            token_verifier=StaticTokenVerifier(auth_token),
        )

    mcp = MCPServer("personal-log-tools", **kwargs)

    @mcp.tool()
    def search_logs(keyword: str, filename: str = "app.log") -> list[str]:
        """[v1] Search a log file and return matching raw lines.

        Args:
            keyword: Case-insensitive text to find.
            filename: Log filename inside the server data directory.
        """
        return [item["raw"] for item in read_matching_lines(filename, keyword)]

    @mcp.tool()
    def search_logs_v2(
        keyword: str,
        filename: str = "app.log",
        limit: int = 20,
    ) -> dict[str, Any]:
        """[v2] Search logs and return structured matches with metadata.

        Args:
            keyword: Case-insensitive text to find.
            filename: Log filename inside the server data directory.
            limit: Maximum number of newest matches to return (1-100).
        """
        safe_limit = max(1, min(limit, 100))
        matches = read_matching_lines(filename, keyword)
        return {
            "api_version": "2.0",
            "filename": filename,
            "keyword": keyword,
            "total_matches": len(matches),
            "returned_matches": min(len(matches), safe_limit),
            "matches": matches[-safe_limit:],
        }

    @mcp.tool()
    def get_recent_errors(limit: int = 10, filename: str = "app.log") -> dict[str, Any]:
        """Return the most recent ERROR log entries.

        Args:
            limit: Maximum number of newest errors to return (1-100).
            filename: Log filename inside the server data directory.
        """
        safe_limit = max(1, min(limit, 100))
        errors = read_matching_lines(filename, "ERROR")
        return {
            "filename": filename,
            "total_errors": len(errors),
            "errors": errors[-safe_limit:],
        }

    @mcp.resource("server://info")
    def server_info() -> str:
        """Publish server, tool version, capability and deprecation metadata."""
        return json.dumps(
            {
                "name": "personal-log-tools",
                "version": SERVER_VERSION,
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "capabilities": ["log-search", "recent-errors", "structured-results"],
                "tools": {
                    "search_logs": {
                        "version": "1.0.0",
                        "deprecated": True,
                        "replacement": "search_logs_v2",
                    },
                    "search_logs_v2": {"version": "2.0.0", "deprecated": False},
                    "get_recent_errors": {"version": "1.0.0", "deprecated": False},
                },
            },
            ensure_ascii=False,
        )

    return mcp


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Personal log analysis MCP server")
    parser.add_argument("--transport", choices=["stdio", "http"], default="stdio")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    port = int(os.getenv("PORT", "8086"))
    if args.transport == "http":
        token = os.getenv("MCP_AUTH_TOKEN")
        if not token:
            raise RuntimeError("MCP_AUTH_TOKEN must be set for HTTP transport")
        build_server(token, port).run(
            transport="streamable-http",
            host="0.0.0.0",
            port=port,
        )
    else:
        build_server().run()


if __name__ == "__main__":
    main()
