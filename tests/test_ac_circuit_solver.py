import math

import pytest

from calc_suite.ac_circuit_solver import polar, solve_ac


def test_resistor_divider_ac_phasors():
    result = solve_ac(["0", "in", "out"], 50,
                      resistors=[("in", "out", 1000), ("out", "0", 1000)],
                      voltage_sources=[("in", "0", 12)])
    assert result["node_voltages_rms"]["out"] == pytest.approx(6 + 0j)


def test_series_rl_current():
    frequency = 50
    result = solve_ac(["0", "n"], frequency,
                      resistors=[("n", "0", 10)],
                      inductors=[("n", "0", 1 / (2 * math.pi * frequency))],
                      voltage_sources=[("n", "0", 10)])
    assert result["node_voltages_rms"]["n"] == pytest.approx(10 + 0j)
    current = result["voltage_source_currents_rms"][0]
    assert current == pytest.approx(-0.5 + 0.5j)


def test_capacitor_admittance():
    result = solve_ac(["0", "n"], 50,
                      capacitors=[("n", "0", 1 / (2 * math.pi * 50))],
                      current_sources=[("0", "n", 1)])
    assert result["node_voltages_rms"]["n"] == pytest.approx(-1j)


def test_polar_conversion():
    assert polar(1j) == pytest.approx((1, 90))


def test_invalid_frequency_rejected():
    with pytest.raises(ValueError, match="positive"):
        solve_ac(["0", "n"], 0, resistors=[("n", "0", 10)])
