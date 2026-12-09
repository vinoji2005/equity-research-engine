"""Data providers. Each returns a sealed Snapshot or raises ProviderError."""

from __future__ import annotations

from datetime import date
from typing import Protocol

from .models import Snapshot


class ProviderError(RuntimeError):
    """Raised when a source cannot return data for a ticker."""


class Provider(Protocol):
    name: str

    def fetch(self, ticker: str) -> Snapshot: ...


# Fields we ask for. A missing key from the source becomes None, never a guess.
YFINANCE_FIELDS = {
    "price": "currentPrice",
    "market_cap": "marketCap",
    "shares_outstanding": "sharesOutstanding",
    "total_revenue": "totalRevenue",
    "net_income": "netIncomeToCommon",
    "total_debt": "totalDebt",
    "total_cash": "totalCash",
    "book_value_per_share": "bookValue",
    "currency": "currency",
}


class YFinanceProvider:
    name = "yfinance"

    def fetch(self, ticker: str) -> Snapshot:
        import yfinance  # imported lazily so tests run without network

        try:
            info = yfinance.Ticker(ticker).info
        except Exception as exc:  # network and parsing errors vary by version
            raise ProviderError(f"yfinance failed for {ticker}: {exc}") from exc

        if not info or "symbol" not in info and "shortName" not in info:
            raise ProviderError(f"yfinance returned no data for {ticker}")

        fields = {key: info.get(src) for key, src in YFINANCE_FIELDS.items()}
        return Snapshot(
            ticker=ticker,
            source=self.name,
            as_of=date.today(),
            fields=fields,
        ).seal()
