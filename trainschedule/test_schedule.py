"""Tests for timetable reachability, centered on connections that timing breaks."""

from schedule import path_exists

import pytest

# Train 1: A(t0) -> B(t1) -> C(t2); train 2: E(t0) -> B(t1) -> D(t2).
TWO_TRAINS = {1: ["A", "B", "C"], 2: ["E", "B", "D"]}

# Train 2 reaches B at t2, but train 1 already left B at t1.
THREE_TRAINS = {
    1: ["A", "B", "C"],
    2: ["F", "E", "B", "D"],
    3: ["F", "E", "D", "G"],
}

# Reaching A only at t3 means missing every connection out of B.
LATE_START = {1: ["X", "X", "X", "A", "B"], 2: ["X", "X", "B", "C"]}


@pytest.mark.parametrize(
    ("schedule", "origin", "destination", "expected"),
    [
        (TWO_TRAINS, "A", "D", True),  # transfer at B onto train 2
        (TWO_TRAINS, "B", "D", True),
        (TWO_TRAINS, "E", "C", True),  # transfer at B onto train 1
        (TWO_TRAINS, "A", "E", False),  # E is only ever a train's first stop
        (TWO_TRAINS, "B", "A", False),  # cannot ride backwards
        (THREE_TRAINS, "A", "D", True),
        (THREE_TRAINS, "A", "G", False),  # reaches D at t3, train 3 left D at t2
        (THREE_TRAINS, "E", "C", False),  # reaches B at t2, train 1 left B at t1
        (THREE_TRAINS, "E", "G", True),  # E -> D on train 3, D -> G on train 3
        (LATE_START, "A", "C", False),  # arrives at B after train 2 has gone
        (LATE_START, "X", "C", True),
    ],
)
def test_reachability(schedule, origin, destination, expected):
    assert path_exists(schedule, origin, destination) is expected


def test_origin_equals_destination():
    assert path_exists(TWO_TRAINS, "A", "A") is True


def test_unknown_origin_is_unreachable():
    assert path_exists(TWO_TRAINS, "Z", "A") is False
