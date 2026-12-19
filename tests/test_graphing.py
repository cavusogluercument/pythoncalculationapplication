import numpy as np
import pytest

from calc_suite.graphing import sample


def test_polynomial():
    x, y = sample("x^2", -2, 2, 5)
    np.testing.assert_allclose(y, x**2)


def test_constant():
    _, y = sample("3", 0, 1, 5)
    np.testing.assert_allclose(y, np.full(5, 3))


def test_invalid_bounds():
    with pytest.raises(ValueError):
        sample("x", 2, 1)


def test_nonreal_domain():
    _, y = sample("sqrt(x)", -1, 1, 3)
    assert np.isnan(y[0])
    assert y[-1] == 1
