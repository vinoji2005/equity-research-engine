"""Command-line entry point."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .providers import ProviderError, YFinanceProvider


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="equity-research")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    snap = sub.add_parser("snapshot", help="Fetch and print a sealed snapshot for a ticker")
    snap.add_argument("ticker", help="NSE ticker with .NS suffix, e.g. RELIANCE.NS")

    args = parser.parse_args(argv)

    if args.command == "snapshot":
        try:
            result = YFinanceProvider().fetch(args.ticker)
        except ProviderError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(json.dumps(result.model_dump(mode="json"), indent=2))
        return 0
    return 2
