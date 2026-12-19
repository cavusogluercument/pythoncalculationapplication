from fractions import Fraction

from calc_suite.matrix import solve


def test_unique():
    result = solve([[2, 1], [1, -1]], [5, 1])
    assert result["solution"] == [2, 1]
    assert result["status"] == "unique"


def test_fraction():
    assert solve([[3]], [1])["solution"] == [Fraction(1, 3)]


def test_infinite():
    assert solve([[1, 2], [2, 4]], [3, 6])["status"] == "infinite"


def test_inconsistent():
    assert solve([[1, 2], [2, 4]], [3, 7])["status"] == "inconsistent"
