import pytest

from calc_suite import mechanical as m


def test_stress():
    assert m.stress(100, 0.01) == 10000


def test_beam():
    assert m.beam_deflection(3, 2, 4, 2) == 1


def test_reynolds():
    assert m.reynolds(1000, 1, 0.01, 0.001) == 10000


def test_invalid():
    with pytest.raises(ValueError):
        m.stress(100, 0)
