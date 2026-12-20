import math

import pytest

from calc_suite.ac_circuit_solver import polar, solve_ac


def test_resistor_divider_ac_phasors():
    result = solve_ac(["0", "in", "out"], 50,
                      resistors=[("in", "out", 1000), ("out", "0", 1000)],
                      voltage_sources=[("in", "0", 12)])
    assert result["node_voltages_rms"]["out"] == pytest.approx(6 + 0j)


def test_parallel_rl_source_current():
    frequency = 50
    result = solve_ac(["0", "n"], frequency,
                      resistors=[("n", "0", 10)],
                      inductors=[("n", "0", 1 / (2 * math.pi * frequency))],
                      voltage_sources=[("n", "0", 10)])
    assert result["node_voltages_rms"]["n"] == pytest.approx(10 + 0j)
    assert result["voltage_source_currents_rms"][0] == pytest.approx(-1 + 10j)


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



def test_series_rlc_impedance_at_resonance_is_resistive():
    from calc_suite.ac_circuit_solver import impedance

    frequency = 50.0
    inductance = 0.1
    capacitance = 1 / ((2 * math.pi * frequency) ** 2 * inductance)
    value = impedance(10, inductance, capacitance, frequency)
    assert value.real == pytest.approx(10)
    assert value.imag == pytest.approx(0, abs=1e-10)


def test_complex_power_for_resistive_load():
    from calc_suite.ac_circuit_solver import complex_power

    result = complex_power(10 + 0j, 2 + 0j)
    assert result["active_w"] == pytest.approx(20)
    assert result["reactive_var"] == pytest.approx(0)
    assert result["apparent_va"] == pytest.approx(20)
    assert result["power_factor"] == pytest.approx(1)


def test_complex_power_for_inductive_load():
    from calc_suite.ac_circuit_solver import complex_power

    result = complex_power(10 + 0j, -1j)
    assert result["active_w"] == pytest.approx(0)
    assert result["reactive_var"] == pytest.approx(10)


def test_frequency_sweep_resistor_divider_is_flat():
    from calc_suite.ac_circuit_solver import frequency_sweep

    result = frequency_sweep(
        ["0", "in", "out"], [10, 50, 1000],
        resistors=[("in", "out", 1000), ("out", "0", 1000)],
        voltage_sources=[("in", "0", 12)], output_node="out",
    )
    assert result["magnitude"] == pytest.approx([6, 6, 6])
    assert result["phase_deg"] == pytest.approx([0, 0, 0])


def test_frequency_sweep_rejects_invalid_frequency():
    from calc_suite.ac_circuit_solver import frequency_sweep

    with pytest.raises(ValueError):
        frequency_sweep(["0", "n"], [10, 0], resistors=[("n", "0", 10)])
