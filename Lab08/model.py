"""Immutable algebraic data model for order lifecycle states."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol, TypeAlias


Event: TypeAlias = Literal["pay", "ship", "deliver", "cancel"]


class HasOrderId(Protocol):
    """Structural contract shared by every order state."""

    order_id: str


@dataclass(frozen=True, slots=True)
class Created:
    order_id: str


@dataclass(frozen=True, slots=True)
class Paid:
    order_id: str


@dataclass(frozen=True, slots=True)
class Shipped:
    order_id: str


@dataclass(frozen=True, slots=True)
class Delivered:
    order_id: str


@dataclass(frozen=True, slots=True)
class Cancelled:
    order_id: str


OrderState: TypeAlias = Created | Paid | Shipped | Delivered | Cancelled
