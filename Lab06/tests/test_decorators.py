import pytest

from decorators import cached, retries, timed


def test_cached_ttl_hit_and_expiration() -> None:
    now = [100.0]
    computations = 0

    @cached(ttl=2.0, time_fn=lambda: now[0])
    def double(value: int) -> int:
        nonlocal computations
        computations += 1
        return value * 2

    assert double(10) == 20
    assert double(10) == 20
    assert computations == 1
    now[0] += 2.0
    assert double(10) == 20
    assert computations == 2


def test_cached_invalidate_by_predicate_and_clear() -> None:
    calls = 0

    @cached()
    def find_user(*, user_id: int) -> str:
        nonlocal calls
        calls += 1
        return f"user-{user_id}"

    assert find_user(user_id=42) == "user-42"
    assert find_user(user_id=7) == "user-7"
    removed = find_user.cache_invalidate(
        lambda args, kwargs: kwargs.get("user_id") == 42
    )
    assert removed == 1
    assert find_user(user_id=42) == "user-42"
    assert calls == 3
    find_user.cache_clear()
    assert find_user(user_id=7) == "user-7"
    assert calls == 4


def test_cached_normalizes_keyword_order_and_preserves_metadata() -> None:
    calls = 0

    @cached()
    def combine(*, left: int, right: int) -> int:
        """Combine two values."""
        nonlocal calls
        calls += 1
        return left + right

    assert combine(left=2, right=3) == 5
    assert combine(right=3, left=2) == 5
    assert calls == 1
    assert combine.__name__ == "combine"
    assert combine.__doc__ == "Combine two values."
    assert combine.__wrapped__(left=4, right=5) == 9


def test_cached_requires_hashable_arguments() -> None:
    @cached()
    def count_items(items: list[int]) -> int:
        return len(items)

    with pytest.raises(TypeError):
        count_items([1, 2])


def test_retries_success_after_failures_without_real_sleep() -> None:
    attempts = 0
    waits: list[float] = []
    logs: list[str] = []

    @retries(
        attempts=3,
        exceptions=(OSError,),
        delay=0.1,
        backoff=2.0,
        jitter=0.2,
        sleep=waits.append,
        random_fn=lambda: 0.5,
        logger=logs.append,
    )
    def flaky() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise OSError("temporary")
        return "ok"

    assert flaky() == "ok"
    assert attempts == 3
    assert waits == pytest.approx([0.2, 0.3])
    assert len(logs) == 2


def test_retries_reraises_last_exception_after_limit() -> None:
    waits: list[float] = []

    @retries(attempts=2, exceptions=(OSError,), sleep=waits.append)
    def unavailable() -> None:
        raise OSError("offline")

    with pytest.raises(OSError, match="offline"):
        unavailable()
    assert waits == [0.0]


def test_retries_do_not_catch_unlisted_exceptions() -> None:
    @retries(attempts=4, exceptions=(TimeoutError,))
    def invalid() -> None:
        raise ValueError("not retryable")

    with pytest.raises(ValueError, match="not retryable"):
        invalid()


def test_retries_preserves_metadata_and_validates_attempts() -> None:
    @retries(attempts=1)
    def named() -> str:
        """Function documentation."""
        return "done"

    assert named.__name__ == "named"
    assert named.__doc__ == "Function documentation."
    assert named.__wrapped__() == "done"
    with pytest.raises(ValueError):
        retries(attempts=0)


def test_timed_uses_injected_clock_and_preserves_metadata() -> None:
    ticks = iter((1.0, 1.012345))
    logs: list[str] = []

    @timed("work", unit="ms", logger=logs.append, clock=lambda: next(ticks))
    def square(value: int) -> int:
        """Return a square for the timing test."""
        return value * value

    assert square(5) == 25
    assert square.__name__ == "square"
    assert square.__doc__ == "Return a square for the timing test."
    assert square.__wrapped__(4) == 16
    assert "work took 12.345 ms" in logs[0]


def test_timed_logs_when_wrapped_function_raises() -> None:
    ticks = iter((0.0, 0.25))
    logs: list[str] = []

    @timed(unit="s", logger=logs.append, clock=lambda: next(ticks))
    def fail() -> None:
        raise RuntimeError("problem")

    with pytest.raises(RuntimeError, match="problem"):
        fail()
    assert "fail took 0.250 s" in logs[0]
