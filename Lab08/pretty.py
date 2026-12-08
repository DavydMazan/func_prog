"""Human-readable rendering for order states."""
from __future__ import annotations

from model import Cancelled, Created, Delivered, HasOrderId, OrderState, Paid, Shipped


def order_reference(state: HasOrderId) -> str:
    """Get an order identifier from any object with the documented shape."""
    return state.order_id


def render_state(state: OrderState) -> str:
    """Render an order state using structural pattern matching."""
    order_id = order_reference(state)
    match state:
        case Created():
            label = "створено"
        case Paid():
            label = "оплачено"
        case Shipped():
            label = "відправлено"
        case Delivered():
            label = "доставлено"
        case Cancelled():
            label = "скасовано"
    return f"Замовлення {order_id}: {label}."
