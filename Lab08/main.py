"""Run a short order-state transition example."""
from model import Created
from pretty import render_state
from transitions import apply_events


def main() -> None:
    initial = Created("ORD-2026-008")
    final = apply_events(initial, ("pay", "ship", "deliver"))
    print("Початковий стан:", render_state(initial))
    print("Кінцевий стан:   ", render_state(final))


if __name__ == "__main__":
    main()
