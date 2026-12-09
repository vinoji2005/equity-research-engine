# equity-research-engine

An educational research tool for Indian listed stocks (NSE), mutual funds (AMFI), and ETFs. It shows sourced data, descriptive metrics, and screens with their inputs. It does not place orders and does not recommend what to buy or sell.

> **Educational use only.** Nothing here is investment advice, a recommendation to buy or sell, or a SEBI-registered service. Consult a SEBI-registered investment adviser before making any investment decision.

## Principles

- Python computes every number. Metrics return `None` when an input is missing. They never guess.
- Every value shows its source and as-of date, and every snapshot carries a SHA-256 seal.
- Output describes data. It never labels a stock or fund as a "pick", "buy", or "sell".
- The MCP server is read-only. It has no order, portfolio, or trading tools.
- Data is fetched at runtime. Raw market data is not committed to this repository.
- API keys come from environment variables only.

## Features

- `equity-research snapshot RELIANCE.NS`: sourced fundamentals for an NSE stock or ETF (yfinance).
- Descriptive metrics: P/E, P/B, net margin, and net debt to market cap.
- Mutual funds: latest AMFI NAV and scheme search from the official NAVAll file.
- MCP server (`equity-research-mcp`): the same data for Claude, Copilot, or Codex over stdio.
- Streamlit page: a browser view of one stock snapshot.

## Connecting an AI assistant (MCP)

Install the package, then register the server. The path below is the venv command.

```bash
# Claude Code
claude mcp add equity-research -- /absolute/path/to/.venv/bin/equity-research-mcp
```

For Codex or GitHub Copilot, add a stdio server with the same command. Check your client's docs for the exact config syntax.

Tools: `get_stock_snapshot`, `get_stock_metrics`, `search_funds`, `get_fund_nav`. Every response includes the educational disclaimer.

## Data caveats

- yfinance figures are not verified against filings. Some fields can be stale or wrong.
- AMFI NAVs come from the official file. NAVs for suspended schemes are skipped.

## Status

Milestones: M0 skeleton, M1 snapshots (stocks and ETFs via yfinance, MFs via AMFI), M2 metrics, M3 read-only MCP server. Next: M4 screens and a fuller browser page.

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
mypy src
```
