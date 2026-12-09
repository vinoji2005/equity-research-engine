"""Descriptive metrics computed from a sealed Snapshot.

These describe a company's numbers. They are not valuations or buy/sell signals.
A metric is None when any input is missing, so nothing is guessed.
"""

from __future__ import annotations

from dataclasses import dataclass

from .models import Snapshot


@dataclass(frozen=True)
class Metric:
    name: str
    value: float | None
    unit: str
    note: str


def _num(snap: Snapshot, name: str) -> float | None:
    value = snap.value(name)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def _ratio(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator is None or denominator == 0:
        return None
    return numerator / denominator


def compute_metrics(snap: Snapshot) -> list[Metric]:
    price = _num(snap, "price")
    shares = _num(snap, "shares_outstanding")
    net_income = _num(snap, "net_income")
    revenue = _num(snap, "total_revenue")
    book_ps = _num(snap, "book_value_per_share")
    debt = _num(snap, "total_debt")
    cash = _num(snap, "total_cash")

    market_cap = price * shares if price is not None and shares is not None else None

    return [
        Metric(
            "pe_ratio",
            _ratio(market_cap, net_income),
            "x",
            "Market cap divided by net income. Negative or missing earnings give None.",
        ),
        Metric(
            "price_to_book",
            _ratio(price, book_ps),
            "x",
            "Price divided by book value per share.",
        ),
        Metric(
            "net_margin",
            _ratio(net_income, revenue),
            "ratio",
            "Net income divided by total revenue.",
        ),
        Metric(
            "net_debt_to_market_cap",
            _ratio(
                (debt - cash) if debt is not None and cash is not None else None,
                market_cap,
            ),
            "ratio",
            "(Total debt minus cash) divided by market cap. Negative means net cash.",
        ),
    ]


def metrics_as_dict(snap: Snapshot) -> dict[str, float | None]:
    return {m.name: m.value for m in compute_metrics(snap)}
