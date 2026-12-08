"""Tests for immutable order states and valid/invalid transitions."""
from dataclasses import FrozenInstanceError, dataclass

import pytest

from model import Cancelled, Created, Delivered, HasOrderId, Paid, Shipped
from pretty import order_reference, render_state
from transitions import InvalidTransition, apply_events, transition


def test_created_can_be_paid() -> None:
    assert transition(Created("A-1"), "pay") == Paid("A-1")


def test_created_can_be_cancelled() -> None:
    assert transition(Created("A-1"), "cancel") == Cancelled("A-1")


def test_paid_order_can_be_shipped_then_delivered() -> None:
    assert apply_events(Created("A-1"), ("pay", "ship", "deliver")) == Delivered("A-1")


def test_paid_order_can_be_cancelled() -> None:
    assert transition(Paid("A-2"), "cancel") == Cancelled("A-2")


@pytest.mark.parametrize(
    ("state", "event"),
    [
        (Created("A-1"), "ship"),
        (Created("A-1"), "deliver"),
        (Paid("A-1"), "pay"),
        (Shipped("A-1"), "cancel"),
        (Delivered("A-1"), "cancel"),
        (Cancelled("A-1"), "pay"),
    ],
)
def test_invalid_transition_is_rejected(state: object, event: object) -> None:
    with pytest.raises(InvalidTransition):
        transition(state, event)  # type: ignore[arg-type]


def test_failed_event_sequence_does_not_mutate_initial_state() -> None:
    initial = Created("A-3")
    with pytest.raises(InvalidTransition):
        apply_events(initial, ("pay", "deliver"))
    assert initial == Created("A-3")


def test_state_dataclasses_are_immutable() -> None:
    state = Created("A-4")
    with pytest.raises(FrozenInstanceError):
        state.order_id = "changed"  # type: ignore[misc]


def test_render_covers_every_state() -> None:
    states = (
        Created("A-5"), Paid("A-5"), Shipped("A-5"),
        Delivered("A-5"), Cancelled("A-5"),
    )
    labels = ("створено", "оплачено", "відправлено", "доставлено", "скасовано")
    assert tuple(render_state(state) for state in states) == tuple(
        f"Замовлення A-5: {label}." for label in labels
    )


def test_protocol_accepts_any_object_with_order_id() -> None:
    @dataclass
    class ExternalOrder:
        order_id: str

    order: HasOrderId = ExternalOrder("EXT-1")
    assert order_reference(order) == "EXT-1"
