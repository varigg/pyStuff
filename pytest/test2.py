import logging
import sys

import pytest


@pytest.mark.bad
def test_fail():
    print("some information about the test")
    print("context for error", file=sys.stderr)
    logging.error("logging the error")
    assert ["banana", "apple"] == ["banana", "apple", "orange"]


def test_success():
    print("more output")
    assert 5 == 5
