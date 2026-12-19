import math

import pytest

from calc_suite import core


def test_basic_arithmetic():
    assert core.add(2, 3) == 5
    assert core.subtract(7, 4) == 3
    assert core.multiply(3, 4) == 12
    assert core.divide(8, 2) == 4


def test_division_by_zero():
    with pytest.raises(ValueError, match="zero"):
        core.divide(1, 0)


def test_geometry():
    assert core.triangle_area(10, 4) == 20
    assert core.hypotenuse(3, 4) == 5


def test_quadratic_real_and_complex_roots():
    assert core.quadratic_roots(1, -3, 2) == (2 + 0j, 1 + 0j)
    roots = core.quadratic_roots(1, 0, 1)
    assert roots[0].imag == pytest.approx(1)
    assert roots[1].imag == pytest.approx(-1)


def test_combinations():
    assert core.combinations(5, 2) == 10
    with pytest.raises(ValueError):
        core.combinations(2, 3)


def test_science_calculations():
    assert core.half_life_remaining(100, 10, 10) == pytest.approx(50)
    assert core.ohms_law_voltage(2, 5) == 10
    assert core.bmi(80, 2) == 20
    assert core.mean([2, 4, 6]) == 4


def test_invalid_physical_inputs():
    with pytest.raises(ValueError):
        core.triangle_area(-1, 2)
    with pytest.raises(ValueError):
        core.bmi(70, 0)


def test_non_finite_inputs_are_rejected():
    with pytest.raises(ValueError, match="finite"):
        core.add(math.inf, 1)
