import numpy as np
import pytest

from calc_suite.transient_solver import simulate_series_transient


def test_rc_step_response_matches_analytic_endpoint():
    result = simulate_series_transient(1000, 5, 1.0, capacitance=100e-6)
    expected = 5 * (1 - np.exp(-1.0 / (1000 * 100e-6)))
    assert result["capacitor_voltage_v"][-1] == pytest.approx(expected, rel=1e-5)
    assert result["current_a"][-1] < 1e-4
    assert result["topology"] == "RC"


def test_rl_step_response_matches_analytic_endpoint():
    result = simulate_series_transient(10, 12, 1.0, inductance=0.1)
    expected = (12 / 10) * (1 - np.exp(-10 * 1.0 / 0.1))
    assert result["current_a"][-1] == pytest.approx(expected, rel=1e-5)
    assert result["topology"] == "RL"


def test_rlc_initial_conditions_and_waveform_lengths():
    result = simulate_series_transient(
        10, 5, 0.2, capacitance=100e-6, inductance=10e-3,
        initial_capacitor_voltage=1.0, initial_inductor_current=0.0, samples=500)
    assert result["capacitor_voltage_v"][0] == pytest.approx(1.0)
    assert result["current_a"][0] == pytest.approx(0.0)
    assert len(result["time_s"]) == 500
    assert result["topology"] == "RLC"


@pytest.mark.parametrize("kwargs", [
    {"resistance": 0, "voltage_step": 5, "stop_time": 1, "capacitance": 1e-6},
    {"resistance": 10, "voltage_step": 5, "stop_time": 1},
    {"resistance": 10, "voltage_step": 5, "stop_time": 1, "capacitance": -1},
])
def test_invalid_transient_inputs(kwargs):
    with pytest.raises(ValueError):
        simulate_series_transient(**kwargs)
