import pytest

from calc_suite.statistics import anova, compare, describe, mean_interval, normality, regression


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


def test_correlation():
    assert compare([1, 2, 3], [2, 4, 6], "Pearson correlation")["statistic"] == pytest.approx(1)


def test_welch():
    assert compare([1, 2, 3], [1, 2, 3], "Welch t-test")["p_value"] == pytest.approx(1)


def test_interval():
    result = mean_interval([1, 2, 3])
    assert result["lower"] < 2 < result["upper"]


def test_anova():
    assert anova([[1, 2, 3], [1, 2, 3]])["p_value"] == pytest.approx(1)


def test_normality():
    assert 0 <= normality([1, 2, 3, 4, 5])["p_value"] <= 1
