import pytest

from equity_research import cli
from equity_research.providers import ProviderError


def test_snapshot_error_exits_nonzero(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def fail(self: object, ticker: str) -> None:
        raise ProviderError("no network")

    monkeypatch.setattr(cli.YFinanceProvider, "fetch", fail)
    assert cli.main(["snapshot", "RELIANCE.NS"]) == 1
    assert "no network" in capsys.readouterr().err
