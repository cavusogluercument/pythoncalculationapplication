import math

import pytest

from calc_suite.three_phase import (
    compensation_capacitance,
    delta_phase_values,
    phase_impedances_power,
    power_from_line_values,
    star_phase_values,
)


def test_balanced_power():
    result = power_from_line_values(400, 10, 0.8)
    assert result["apparent_va"] == pytest.approx(math.sqrt(3) * 4000)
    assert result["active_w"] == pytest.approx(math.sqrt(3) * 3200)
    assert result["reactive_var"] == pytest.approx(math.sqrt(3) * 2400)


def test_star_delta_phase_relationships():
    star = star_phase_values(400, 10)
    delta = delta_phase_values(400, 10)
    assert star["phase_voltage_v"] == pytest.approx(400 / math.sqrt(3))
    assert delta["phase_voltage_v"] == 400
    assert delta["phase_current_a"] == pytest.approx(10 / math.sqrt(3))


def test_compensation_bank_star_and_delta():
    star = compensation_capacitance(10000, 400, 50, 0.8, 0.95, "star")
    delta = compensation_capacitance(10000, 400, 50, 0.8, 0.95, "delta")
    assert star["required_kvar"] > 0
    assert delta["per_phase_capacitance_f"] == pytest.approx(star["per_phase_capacitance_f"] / 3)


def test_compensation_no_change_returns_zero():
    result = compensation_capacitance(1000, 400, 50, 0.9, 0.9)
    assert result["required_kvar"] == 0
    assert result["per_phase_capacitance_f"] == 0


def test_unbalanced_complex_power():
    result = phase_impedances_power([230, 230, 230], [10, 10, 10])
    assert result["active_w"] == pytest.approx(6900)
    assert result["reactive_var"] == pytest.approx(0)


def test_reject_invalid_power_factor():
    with pytest.raises(ValueError):
        power_from_line_values(400, 10, 1.2)
