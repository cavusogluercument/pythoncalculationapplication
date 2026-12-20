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



def test_balanced_phase_sequence_and_line_voltages():
    from calc_suite.three_phase import line_to_line_phasors, phase_sequence_phasors

    phases = phase_sequence_phasors(400, "ABC")
    lines = line_to_line_phasors(phases)
    assert abs(phases["A"]) == pytest.approx(400 / math.sqrt(3))
    assert abs(lines["AB"]) == pytest.approx(400)
    assert abs(lines["BC"]) == pytest.approx(400)
    assert abs(lines["CA"]) == pytest.approx(400)


def test_reverse_phase_sequence_changes_b_phase_angle():
    from calc_suite.three_phase import phase_sequence_phasors

    abc = phase_sequence_phasors(400, "ABC")
    acb = phase_sequence_phasors(400, "ACB")
    assert math.degrees(math.atan2(abc["B"].imag, abc["B"].real)) == pytest.approx(-120)
    assert math.degrees(math.atan2(acb["B"].imag, acb["B"].real)) == pytest.approx(120)


def test_balanced_currents_have_zero_neutral_current():
    from calc_suite.three_phase import neutral_current, phase_sequence_phasors

    voltages = phase_sequence_phasors(400)
    currents = {key: value / 23 for key, value in voltages.items()}
    assert abs(neutral_current(currents)) == pytest.approx(0, abs=1e-12)


def test_unbalanced_currents_produce_neutral_current():
    from calc_suite.three_phase import neutral_current

    result = neutral_current({"A": 10 + 0j, "B": 8 - 2j, "C": 7 + 1j})
    assert result == pytest.approx(-25 + 1j)
    assert abs(result) == pytest.approx(math.sqrt(626))


def test_phase_sequence_rejects_invalid_sequence():
    from calc_suite.three_phase import phase_sequence_phasors

    with pytest.raises(ValueError):
        phase_sequence_phasors(400, "XYZ")
