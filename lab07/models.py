"""Typed records and ranking model for the online shop order variant."""

from __future__ import annotations

from dataclasses import dataclass
from functools import total_ordering
from types import NotImplementedType


@total_ordering
@dataclass(frozen=True, slots=True)
class OrderRank:
    """Order ranking by adjusted total, then by order identifier."""

    total: float
    order_id: int

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, OrderRank):
            return NotImplemented
        return (self.total, self.order_id) == (other.total, other.order_id)

    def __lt__(self, other: object) -> bool | NotImplementedType:
        if not isinstance(other, OrderRank):
            return NotImplemented
        return (self.total, self.order_id) < (other.total, other.order_id)
