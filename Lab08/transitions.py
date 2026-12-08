"""Pure transition functions for order lifecycle states."""
from __future__ import annotations

from collections.abc import Iterable

from model import (
    Cancelled,
    Created,
    Delivered,
    Event,
    OrderState,
    Paid,
    Shipped,
)


class InvalidTransition(ValueError):
    """Raised when an event is not allowed for the current state."""


def transition(state: OrderState, event: Event) -> OrderState:
    """Return the next immutable state or reject an invalid transition."""
    match (state, event):
        case (Created(order_id=order_id), "pay"):
            return Paid(order_id)
        case (Created(order_id=order_id), "cancel"):
            return Cancelled(order_id)
        case (Paid(order_id=order_id), "ship"):
            return Shipped(order_id)
        case (Paid(order_id=order_id), "cancel"):
            return Cancelled(order_id)
        case (Shipped(order_id=order_id), "deliver"):
            return Delivered(order_id)
        case _:
            raise InvalidTransition(
                f"Event {event!r} is not allowed for {type(state).__name__}."
            )


def apply_events(state: OrderState, events: Iterable[Event]) -> OrderState:
    """Apply events in order without changing the starting state."""
    current = state
    for event in events:
        current = transition(current, event)
    return current
