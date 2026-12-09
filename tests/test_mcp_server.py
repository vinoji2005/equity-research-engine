from __future__ import annotations

import asyncio

from equity_research.mcp_server import build_server

READ_ONLY_TOOLS = {
    "get_stock_snapshot",
    "get_stock_metrics",
    "search_funds",
    "get_fund_nav",
}


def test_mcp_server_exposes_only_read_only_tools() -> None:
    tools = asyncio.run(build_server().list_tools())
    assert {t.name for t in tools} == READ_ONLY_TOOLS
    for tool in tools:
        assert tool.description
