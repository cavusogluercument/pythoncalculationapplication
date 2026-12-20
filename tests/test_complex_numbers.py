import math

import pytest

from calc_suite.complex_numbers import (
    calculate,
    de_moivre,
    from_polar,
    nth_roots,
    phasor_from_rms,
    polar_form,
)


def test_complex_arithmetic():
    assert calculate(3, 4, 1, 2, "add") == 4 + 6j
    assert calculate(3, 4, 1, 2, "subtract") == 2 + 2j
    assert calculate(3, 4, 1, 2, "multiply") == -5 + 10j
    assert calculate(3, 4, 1, 2, "divide") == pytest.approx(2.2 - 0.4j)


def test_polar_round_trip():
    form = polar_form(3, 4)
    assert form["magnitude"] == pytest.approx(5)
    assert from_polar(form["magnitude"], form["angle_deg"]) == pytest.approx(3 + 4j)


def test_de_moivre_matches_integer_power():
    result = de_moivre(2, 30, 3)
    assert result == pytest.approx((2 * complex(math.cos(math.radians(30)),
                                                math.sin(math.radians(30)))) ** 3)


def test_nth_roots_reconstruct_original_number():
    value = 3 + 4j
    roots = nth_roots(value.real, value.imag, 4)
    assert len(roots) == 4
    for root in roots:
        assert root ** 4 == pytest.approx(value)


def test_zero_has_requested_number_of_roots():
    assert nth_roots(0, 0, 3) == [0j, 0j, 0j]


def test_division_by_zero_rejected():
    with pytest.raises(ZeroDivisionError):
        calculate(1, 2, 0, 0, "divide")


@pytest.mark.parametrize("magnitude,angle", [(-1, 0), (math.inf, 0), (1, math.nan)])
def test_invalid_polar_inputs(magnitude, angle):
    with pytest.raises(ValueError):
        from_polar(magnitude, angle)


def test_phasor_rms_conversion():
    value = phasor_from_rms(10, 90)
    assert value.real == pytest.approx(0, abs=1e-10)
    assert value.imag == pytest.approx(10)
