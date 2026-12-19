import pytest

from calc_suite.linear import determinant2, solve2


def test_determinant():
    assert determinant2(1, 2, 3, 4) == -2


def test_solve():
    assert solve2(2, 1, 1, -1, 5, 1) == pytest.approx((2, 1))


def test_singular():
    with pytest.raises(ValueError):
        solve2(1, 2, 2, 4, 3, 6)
