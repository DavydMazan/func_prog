"""Functional processing pipeline for paid online shop orders."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from functools import partial, reduce
from operator import itemgetter, methodcaller
from typing import Any, TypeVar, cast

from loaders import OrderRecord, load_orders
from models import OrderRank

T = TypeVar("T")


def pipeline(value: T, *functions: Callable[[Any], Any]) -> Any:
    """Apply functions left to right, using reduce as required by the lab."""
    return reduce(lambda current, function: function(current), functions, value)


def normalize_order(order: OrderRecord) -> OrderRecord:
    """Return a normalized copy; never modify the caller's record."""
    return {
        "id": int(order["id"]),
        "customer": str(methodcaller("strip")(str(order["customer"]))).title(),
        "total": round(float(order["total"]), 2),
        "status": str(methodcaller("strip")(str(order["status"]))).lower(),
        "city": str(methodcaller("strip")(str(order["city"]))).title(),
    }


def _filter_paid(orders: Iterable[OrderRecord]) -> list[OrderRecord]:
    return list(filter(lambda order: order["status"] == "paid", orders))


def _adjust_order(order: OrderRecord, *, rate: float, fee: float) -> OrderRecord:
    updated = dict(order)
    updated["discount"] = round(updated["total"] * rate, 2)
    updated["fee"] = round(fee, 2)
    updated["total"] = round(updated["total"] - updated["discount"] + updated["fee"], 2)
    return updated


discount_order = partial(_adjust_order, rate=0.10, fee=0.0)
surcharge_order = partial(_adjust_order, rate=0.0, fee=25.0)


def _apply_policy(order: OrderRecord) -> OrderRecord:
    # Remote-city orders receive a delivery fee; other paid orders get 10% off.
    policy = surcharge_order if order["city"].lower() == "kyiv" else discount_order
    return policy(order)


def _adjust(orders: Iterable[OrderRecord]) -> list[OrderRecord]:
    return list(map(_apply_policy, orders))


def _rank(orders: Iterable[OrderRecord]) -> list[OrderRecord]:
    return sorted(orders, key=itemgetter("total", "id"), reverse=True)


def _top(orders: Iterable[OrderRecord], *, count: int) -> list[OrderRecord]:
    return list(orders)[: max(0, count)]


def clean_and_rank(source: object, top: int = 3) -> list[OrderRecord]:
    """Load, normalize, filter, adjust and rank paid orders."""
    result = pipeline(
        source,
        load_orders,
        partial(map, normalize_order),
        list,
        _filter_paid,
        _adjust,
        _rank,
        partial(_top, count=top),
    )
    return cast(list[OrderRecord], result)


def order_ranks(orders: Iterable[OrderRecord]) -> list[OrderRank]:
    """Convert order dictionaries to comparable ranking values."""
    return [OrderRank(float(row["total"]), int(row["id"])) for row in orders]
