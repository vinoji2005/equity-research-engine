from __future__ import annotations

from datetime import date

from equity_research.amfi import find_funds, fund_snapshot, parse_nav_file
from equity_research.metrics import metrics_as_dict
from equity_research.models import Snapshot

SAMPLE_NAV = """Scheme Code;ISIN Div Payout/ ISIN Growth;ISIN Div Reinvestment;Scheme Name;Plan;Option;Net Asset Value;Date

Open Ended Schemes(Equity Scheme - Large Cap Fund)

Aditya Birla Sun Life Mutual Fund

119551;INF209K01YY7;-;Aditya Birla Sun Life Frontline Equity Fund;Regular Plan;Growth;412.5;01-Jan-2025
120503;INF846K01EW2;-;SBI Bluechip Fund;Direct Plan;Growth Option;80.1;02-Jan-2025
999999;-;INF000000001;Suspended Fund;Direct Plan;Growth;N.A.;02-Jan-2025
"""


def _snap(**fields: float | None) -> Snapshot:
    return Snapshot(ticker="X.NS", source="test", as_of=date(2025, 1, 1), fields=fields).seal()


def test_metrics_compute_from_inputs() -> None:
    snap = _snap(
        price=100.0,
        shares_outstanding=10.0,
        net_income=50.0,
        total_revenue=500.0,
        book_value_per_share=20.0,
        total_debt=300.0,
        total_cash=100.0,
    )
    m = metrics_as_dict(snap)
    assert m["pe_ratio"] == 20.0  # market cap 1000 / net income 50
    assert m["price_to_book"] == 5.0
    assert m["net_margin"] == 0.1
    assert m["net_debt_to_market_cap"] == 0.2


def test_metrics_are_none_when_inputs_missing_or_earnings_zero() -> None:
    m = metrics_as_dict(_snap(price=100.0, shares_outstanding=10.0, net_income=0.0))
    assert m["pe_ratio"] is None
    assert m["price_to_book"] is None
    assert m["net_debt_to_market_cap"] is None


def test_parse_nav_skips_headers_categories_and_na_rows() -> None:
    rows = parse_nav_file(SAMPLE_NAV)
    assert [r.scheme_code for r in rows] == ["119551", "120503"]
    assert rows[0].category == "Open Ended Schemes(Equity Scheme - Large Cap Fund)"
    assert rows[0].nav == 412.5
    assert rows[0].nav_date == date(2025, 1, 1)


def test_find_funds_matches_all_words_case_insensitively() -> None:
    rows = parse_nav_file(SAMPLE_NAV)
    assert [r.scheme_code for r in find_funds(rows, "BLUECHIP direct")] == ["120503"]


def test_fund_snapshot_is_sealed_with_fund_date_as_of() -> None:
    row = parse_nav_file(SAMPLE_NAV)[0]
    snap = fund_snapshot(row)
    assert snap.source == "amfi"
    assert snap.as_of == date(2025, 1, 1)
    assert snap.value("nav") == 412.5
    assert len(snap.sha256) == 64
