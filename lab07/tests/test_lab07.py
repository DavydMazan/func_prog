from __future__ import annotations

import io
import json
from functools import partial
from operator import itemgetter, methodcaller
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import pytest

from core import clean_and_rank, discount_order, order_ranks, pipeline, surcharge_order
from loaders import load_orders
from models import OrderRank

SAMPLE: list[dict[str, Any]] = [
    {
        "id": 11,
        "customer": "  alice smith ",
        "total": 1000,
        "status": "paid",
        "city": "Lviv",
    },
    {
        "id": 12,
        "customer": "bob jones",
        "total": 3000,
        "status": "paid",
        "city": "Kyiv",
    },
    {
        "id": 13,
        "customer": "cara lee",
        "total": 500,
        "status": "pending",
        "city": "Odesa",
    },
]


def test_pipeline_and_reduce_order() -> None:
    assert pipeline(3, partial(int.__add__, 1), partial(int.__mul__, 2)) == 8


def test_partial_adjustment_policies() -> None:
    order = {"id": 1, "customer": "A", "total": 100.0, "status": "paid", "city": "Lviv"}
    assert discount_order(order)["total"] == 90.0
    assert surcharge_order(order)["total"] == 125.0
    assert order["total"] == 100.0


def test_loader_json_string_list_and_copy() -> None:
    text = json.dumps(SAMPLE)
    assert load_orders(text) == SAMPLE
    loaded = load_orders(SAMPLE)
    assert loaded == SAMPLE and loaded[0] is not SAMPLE[0]


def test_loader_json_and_csv_paths_and_path_objects() -> None:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        json_path = root / "orders.json"
        csv_path = root / "orders.csv"
        json_path.write_text(json.dumps(SAMPLE), encoding="utf-8")
        csv_path.write_text(
            "id,customer,total,status,city\n11,Alice,1000,paid,Lviv\n",
            encoding="utf-8",
        )
        assert load_orders(str(json_path)) == SAMPLE
        assert load_orders(json_path) == SAMPLE
        assert load_orders(str(csv_path))[0]["customer"] == "Alice"
        assert load_orders(csv_path)[0]["id"] == "11"


def test_loader_open_json_and_csv_files() -> None:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        json_path = root / "orders.json"
        csv_path = root / "orders.csv"
        json_path.write_text(json.dumps(SAMPLE), encoding="utf-8")
        csv_path.write_text(
            "id,customer,total,status,city\n11,Alice,1000,paid,Lviv\n",
            encoding="utf-8",
        )
        with json_path.open(encoding="utf-8") as file:
            assert load_orders(file) == SAMPLE
        with csv_path.open(encoding="utf-8") as file:
            assert load_orders(file)[0]["status"] == "paid"
        assert load_orders(io.StringIO(json.dumps(SAMPLE))) == SAMPLE


def test_loader_rejects_unknown_type_and_missing_fields() -> None:
    with pytest.raises(TypeError):
        load_orders(42)
    with pytest.raises(ValueError, match="missing fields"):
        load_orders([{"id": 1}])


def test_clean_rank_filters_normalizes_adjusts_and_returns_top() -> None:
    original = [dict(row) for row in SAMPLE]
    result = clean_and_rank(SAMPLE, top=2)
    assert [row["id"] for row in result] == [12, 11]
    assert result[0]["total"] == 3025.0
    assert result[1]["customer"] == "Alice Smith"
    assert SAMPLE == original
    assert len(clean_and_rank(SAMPLE, top=-1)) == 0


def test_clean_rank_accepts_csv_string_path() -> None:
    csv_text = "id,customer,total,status,city\n2,alice,200,paid,Lviv\n"
    with TemporaryDirectory() as directory:
        path = Path(directory) / "orders.csv"
        path.write_text(csv_text, encoding="utf-8")
        assert clean_and_rank(str(path))[0]["total"] == 180.0


def test_order_rank_all_comparisons_and_sorting() -> None:
    lower = OrderRank(10.0, 1)
    higher = OrderRank(12.0, 2)
    same = OrderRank(10.0, 1)
    assert lower < higher and lower <= higher
    assert higher > lower and higher >= lower
    assert lower == same and lower != higher
    assert sorted([higher, lower]) == [lower, higher]


def test_order_rank_returns_not_implemented_for_other_types() -> None:
    assert OrderRank.__eq__(OrderRank(1.0, 1), object()) is NotImplemented
    assert OrderRank.__lt__(OrderRank(1.0, 1), object()) is NotImplemented
    with pytest.raises(TypeError):
        _ = OrderRank(1.0, 1) < 5  # type: ignore[operator]


def test_operator_itemgetter_and_methodcaller_examples() -> None:
    names = ["  Bob", " Alice  "]
    assert sorted(map(methodcaller("strip"), names)) == ["Alice", "Bob"]
    records = [{"id": 2, "total": 40}, {"id": 1, "total": 40}]
    assert sorted(records, key=itemgetter("total", "id"))[0]["id"] == 1


def test_order_ranks_and_tie_breaking() -> None:
    ranks = order_ranks([{"id": 2, "total": 5}, {"id": 1, "total": 5}])
    assert sorted(ranks) == [OrderRank(5, 1), OrderRank(5, 2)]
