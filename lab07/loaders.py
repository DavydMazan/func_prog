"""Polymorphic JSON and CSV order loaders."""

from __future__ import annotations

import csv
import io
import json
from functools import singledispatch
from pathlib import Path
from typing import Any

OrderRecord = dict[str, Any]


def _validate(data: Any) -> list[OrderRecord]:
    if not isinstance(data, list) or any(not isinstance(row, dict) for row in data):
        raise ValueError("Orders must be a JSON/CSV array of objects")
    required = {"id", "customer", "total", "status", "city"}
    for index, row in enumerate(data):
        missing = required - row.keys()
        if missing:
            fields = ", ".join(sorted(missing))
            raise ValueError(f"Order {index} is missing fields: {fields}")
    return [dict(row) for row in data]


def _parse_text(text: str, is_csv: bool) -> list[OrderRecord]:
    if is_csv:
        return _validate(list(csv.DictReader(io.StringIO(text))))
    return _validate(json.loads(text))


@singledispatch
def load_orders(source: object) -> list[OrderRecord]:
    """Load orders from supported sources; unsupported types fail clearly."""
    raise TypeError(f"Unsupported order source: {type(source)!r}")


@load_orders.register
def _(source: str) -> list[OrderRecord]:
    stripped = source.lstrip()
    if stripped.startswith("["):
        return _parse_text(source, False)
    path = Path(source)
    return _parse_text(path.read_text(encoding="utf-8"), path.suffix.lower() == ".csv")


@load_orders.register
def _(source: Path) -> list[OrderRecord]:
    text = source.read_text(encoding="utf-8")
    return _parse_text(text, source.suffix.lower() == ".csv")


@load_orders.register(io.TextIOBase)
def _(source: io.TextIOBase) -> list[OrderRecord]:
    name = getattr(source, "name", "")
    return _parse_text(source.read(), str(name).lower().endswith(".csv"))


@load_orders.register(list)
def _(source: list[Any]) -> list[OrderRecord]:
    return _validate(source)
