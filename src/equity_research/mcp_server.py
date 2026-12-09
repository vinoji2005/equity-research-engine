"""Read-only MCP server. Exposes data and metrics to Claude, Copilot, or Codex over stdio.

No tool places orders, stores portfolios, or returns buy/sell advice.
"""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from .amfi import fetch_nav_file, find_funds, fund_snapshot, parse_nav_file
from .metrics import compute_metrics
from .providers import ProviderError, YFinanceProvider

DISCLAIMER = (
    "Educational data only. Not investment advice, not a recommendation to buy or sell, "
    "and not a SEBI-registered service. Consult a SEBI-registered investment adviser "
    "before making any decision."
)

_nav_cache: list[Any] | None = None


def _funds() -> list[Any]:
    global _nav_cache
    if _nav_cache is None:
        _nav_cache = parse_nav_file(fetch_nav_file())
    return _nav_cache


def build_server() -> FastMCP:
    mcp = FastMCP("equity-research", instructions=DISCLAIMER)

    @mcp.tool()
    def get_stock_snapshot(ticker: str) -> dict[str, Any]:
        """Return sourced, dated fundamentals for an NSE stock (e.g. RELIANCE.NS)."""
        try:
            snap = YFinanceProvider().fetch(ticker)
        except ProviderError as exc:
            return {"error": str(exc), "disclaimer": DISCLAIMER}
        return {"snapshot": snap.model_dump(mode="json"), "disclaimer": DISCLAIMER}

    @mcp.tool()
    def get_stock_metrics(ticker: str) -> dict[str, Any]:
        """Return descriptive metrics (P/E, P/B, net margin, net debt ratio) for an NSE stock."""
        try:
            snap = YFinanceProvider().fetch(ticker)
        except ProviderError as exc:
            return {"error": str(exc), "disclaimer": DISCLAIMER}
        metrics = [
            {"name": m.name, "value": m.value, "unit": m.unit, "note": m.note}
            for m in compute_metrics(snap)
        ]
        return {
            "ticker": ticker,
            "as_of": snap.as_of.isoformat(),
            "sha256": snap.sha256,
            "metrics": metrics,
            "disclaimer": DISCLAIMER,
        }

    @mcp.tool()
    def search_funds(query: str, limit: int = 20) -> dict[str, Any]:
        """Search AMFI mutual fund schemes by words in the name. Returns scheme codes and latest NAV."""
        try:
            rows = find_funds(_funds(), query, limit=max(1, min(limit, 100)))
        except ProviderError as exc:
            return {"error": str(exc), "disclaimer": DISCLAIMER}
        return {
            "results": [fund_snapshot(r).model_dump(mode="json") for r in rows],
            "disclaimer": DISCLAIMER,
        }

    @mcp.tool()
    def get_fund_nav(scheme_code: str) -> dict[str, Any]:
        """Return the latest AMFI NAV and metadata for one mutual fund scheme code."""
        try:
            rows = [r for r in _funds() if r.scheme_code == scheme_code]
        except ProviderError as exc:
            return {"error": str(exc), "disclaimer": DISCLAIMER}
        if not rows:
            return {"error": f"no AMFI scheme with code {scheme_code}", "disclaimer": DISCLAIMER}
        return {
            "snapshot": fund_snapshot(rows[0]).model_dump(mode="json"),
            "disclaimer": DISCLAIMER,
        }

    return mcp


def main() -> None:
    build_server().run()
