import pytest


@pytest.fixture
def setup():
    check = {}
    val = check["bad"]
    return val


def test_exception(setup):
    assert setup == 5
