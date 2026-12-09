from datetime import date

from equity_research.models import Snapshot, content_hash


def _snap(**overrides: object) -> Snapshot:
    base: dict[str, object] = {
        "ticker": "RELIANCE.NS",
        "source": "yfinance",
        "as_of": date(2026, 12, 9),
        "fields": {"price": 1300.0, "currency": "INR"},
    }
    base.update(overrides)
    return Snapshot(**base)  # type: ignore[arg-type]


def test_hash_ignores_key_order() -> None:
    assert content_hash({"a": 1, "b": 2}) == content_hash({"b": 2, "a": 1})


def test_seal_changes_when_a_value_changes() -> None:
    original = _snap().seal()
    changed = _snap(fields={"price": 1301.0, "currency": "INR"}).seal()
    assert original.sha256 != changed.sha256


def test_missing_field_returns_none_not_a_guess() -> None:
    assert _snap().value("total_debt") is None
