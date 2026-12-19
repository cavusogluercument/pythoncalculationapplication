import pytest

from calc_suite.statistics import describe, regression


def test_describe():
    result = describe([1, 2, 3])
    assert result["mean"] == 2
    assert result["sample_variance"] == 1


def test_regression():
    result = regression([1, 2, 3], [3, 5, 7])
    assert result["slope"] == pytest.approx(2)
    assert result["intercept"] == pytest.approx(1)


def test_invalid():
    with pytest.raises(ValueError):
        describe([1])
