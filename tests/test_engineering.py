import math

import pytest

from calc_suite import engineering


def test_power():
    assert engineering.power(12, 2) == 24


def test_parallel():
    assert engineering.parallel_resistance(100, 100) == pytest.approx(50)


def test_filters():
    assert engineering.rc_cutoff(1000, 1e-6) == pytest.approx(1000 / (2 * math.pi))
    assert engineering.lc_resonance(1, 1) == pytest.approx(1 / (2 * math.pi))


def test_invalid():
    with pytest.raises(ValueError):
        engineering.parallel_resistance(0, 100)
