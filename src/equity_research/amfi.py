"""AMFI mutual fund NAVs. Official public file, parsed without guessing.

The file is semicolon-separated. Category headers have no semicolons and are skipped.
"""

from __future__ import annotations

import urllib.request
from dataclasses import dataclass
from datetime import date, datetime

from .models import Snapshot
from .providers import ProviderError

NAV_URL = "https://portal.amfiindia.com/spages/NAVAll.txt"
_DATE_FORMAT = "%d-%b-%Y"
_CATEGORY_PREFIXES = ("Open Ended", "Close Ended", "Interval")


@dataclass(frozen=True)
class FundRow:
    scheme_code: str
    scheme_name: str
    category: str
    isin_growth: str
    nav: float
    nav_date: date


def parse_nav_file(text: str) -> list[FundRow]:
    rows: list[FundRow] = []
    category = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if ";" not in line:
            # Section headers and AMC names have no semicolons. Keep only category headers.
            if line.startswith(_CATEGORY_PREFIXES):
                category = line
            continue
        parts = [p.strip() for p in line.split(";")]
        if not parts[0].isdigit():
            continue  # column header row
        # Current AMFI layout: code;isin_payout;isin_reinvest;name;plan;option;nav;date.
        # Older layout without plan/option: code;isin_payout;isin_reinvest;name;nav;date.
        if len(parts) == 8:
            code, isin_payout, _isin_reinvest, name, plan, option, nav_text, date_text = parts
            name = f"{name} - {plan} - {option}"
        elif len(parts) == 6:
            code, isin_payout, _isin_reinvest, name, nav_text, date_text = parts
        else:
            continue
        try:
            nav = float(nav_text)
            nav_date = datetime.strptime(date_text, _DATE_FORMAT).date()
        except ValueError:
            continue  # "N.A." NAVs for suspended or unlisted schemes
        isin_growth = isin_payout if isin_payout not in ("", "-") else ""
        rows.append(
            FundRow(
                scheme_code=code,
                scheme_name=name,
                category=category,
                isin_growth=isin_growth,
                nav=nav,
                nav_date=nav_date,
            )
        )
    return rows


def fetch_nav_file(timeout: float = 30.0) -> str:
    try:
        with urllib.request.urlopen(NAV_URL, timeout=timeout) as resp:
            body: bytes = resp.read()
    except OSError as exc:
        raise ProviderError(f"AMFI download failed: {exc}") from exc
    return body.decode("utf-8", errors="replace")


def fund_snapshot(row: FundRow) -> Snapshot:
    return Snapshot(
        ticker=row.scheme_code,
        source="amfi",
        as_of=row.nav_date,
        fields={
            "scheme_name": row.scheme_name,
            "category": row.category,
            "isin_growth": row.isin_growth,
            "nav": row.nav,
        },
    ).seal()


def find_funds(rows: list[FundRow], query: str, limit: int = 20) -> list[FundRow]:
    terms = query.lower().split()
    matches = [r for r in rows if all(t in r.scheme_name.lower() for t in terms)]
    return matches[:limit]
