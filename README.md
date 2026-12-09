# equity-research-engine

A research tool for Indian listed equities (NSE/BSE). It computes valuations, forensic checks, and screens. It does not place orders and is not investment advice.

## Principles

- Python computes every number. No AI-generated figure enters a calculation without a source and user confirmation.
- Every verdict shows its reasons and the inputs behind them. A check that cannot run returns `unknown`, never `pass`.
- Data is fetched at runtime. Raw market data is not committed to this repository.
- API keys come from environment variables only.

## Status

Milestone M0: project skeleton. Next: M1, the data model and provenance.

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
mypy src
```
