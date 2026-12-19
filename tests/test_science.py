import pytest

from calc_suite import science


def test_kinetic_energy():
    assert science.kinetic_energy(2, 3) == 9


def test_ideal_gas():
    assert science.ideal_gas_pressure(1, 300, 1) == pytest.approx(2494.3387854)


def test_logarithm():
    assert science.logarithm(100, 10) == pytest.approx(2)
    with pytest.raises(ValueError):
        science.logarithm(1, 1)


def test_sine():
    assert science.sine_degrees(30) == pytest.approx(0.5)
