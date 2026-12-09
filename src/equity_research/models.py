"""Data models. Every value carries its source, as-of date, and a content hash."""

from __future__ import annotations

import hashlib
import json
from datetime import date
from typing import Any

from pydantic import BaseModel, Field


def content_hash(payload: dict[str, Any]) -> str:
    """Stable SHA-256 of a JSON-serialisable payload, independent of key order."""
    canonical = json.dumps(payload, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class Snapshot(BaseModel):
    """One fetch of one ticker from one source."""

    ticker: str
    source: str
    as_of: date
    fields: dict[str, float | str | None] = Field(default_factory=dict)
    sha256: str = ""

    def seal(self) -> Snapshot:
        """Return a copy whose hash covers the ticker, source, date, and fields."""
        payload = {
            "ticker": self.ticker,
            "source": self.source,
            "as_of": self.as_of.isoformat(),
            "fields": self.fields,
        }
        return self.model_copy(update={"sha256": content_hash(payload)})

    def value(self, name: str) -> float | str | None:
        """Return a field, or None when the source did not provide it."""
        return self.fields.get(name)
