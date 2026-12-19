import math

import pytest

from calc_suite.electrical import (
    capacitor_energy,
    rlc_impedance,
    three_phase_power,
    transformer_voltage,
    voltage_divider,
)


def test_divider():
    assert voltage_divider(12, 100, 100) == 6


def test_transformer():
    assert transformer_voltage(230, 1000, 100) == 23


def test_power():
    assert three_phase_power(400, 10, 0.8) == pytest.approx(3200*math.sqrt(3))


def test_energy():
    assert capacitor_energy(0.001, 10) == pytest.approx(0.05)


def test_resonance():
    assert rlc_impedance(10, 1, 1, 1/(2*math.pi)) == pytest.approx(10+0j)
