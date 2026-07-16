"""Tests for StockPrice, including a randomized check against a naive model."""

import random

from stock_price import StockPrice

import pytest


def test_out_of_order_updates_and_correction():
    sp = StockPrice()
    sp.update(1, 10)
    sp.update(2, 5)
    assert sp.current() == 5
    assert sp.maximum() == 10

    sp.update(1, 3)  # correction lowers the old maximum
    assert sp.maximum() == 5

    sp.update(4, 2)
    assert sp.minimum() == 2
    assert sp.current() == 2


def test_corrections_move_both_extremes():
    sp = StockPrice()
    sp.update(1, 100)
    sp.update(2, 200)
    sp.update(3, 150)
    assert (sp.maximum(), sp.minimum()) == (200, 100)

    sp.update(2, 50)
    assert (sp.maximum(), sp.minimum()) == (150, 50)

    sp.update(1, 25)
    assert (sp.maximum(), sp.minimum()) == (150, 25)


def test_current_follows_latest_timestamp_not_insertion_order():
    sp = StockPrice()
    for timestamp, price in [(5, 100), (2, 50), (8, 75), (3, 200)]:
        sp.update(timestamp, price)
    assert sp.current() == 75
    assert sp.maximum() == 200
    assert sp.minimum() == 50


def test_empty_tracker_raises():
    sp = StockPrice()
    with pytest.raises(ValueError):
        sp.current()
    with pytest.raises(ValueError):
        sp.maximum()
    with pytest.raises(ValueError):
        sp.minimum()


def test_agrees_with_naive_model_under_random_corrections():
    rng = random.Random(42)
    sp = StockPrice()
    model: dict[int, int] = {}
    for _ in range(2000):
        timestamp = rng.randint(1, 200)  # small range forces many corrections
        price = rng.randint(1, 10_000)
        sp.update(timestamp, price)
        model[timestamp] = price
        assert sp.current() == model[max(model)]
        assert sp.maximum() == max(model.values())
        assert sp.minimum() == min(model.values())
