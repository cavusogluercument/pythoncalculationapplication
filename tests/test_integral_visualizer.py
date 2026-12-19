import math

import numpy as np
import pytest

from calc_suite.integral_visualizer import integral_profile


def test_x_squared_exact_and_midpoint_approximation():
    result = integral_profile("x^2", 0, 3, rectangles=100, method="midpoint")
    assert result["symbolic_result"] == "9"
    assert result["exact_value"] == pytest.approx(9.0)
    assert result["riemann_sum"] == pytest.approx(9.0, abs=0.001)
    assert result["absolute_error"] < 0.001


def test_left_and_right_sums_bracket_increasing_function():
    left = integral_profile("x", 0, 2, rectangles=20, method="left")
    right = integral_profile("x", 0, 2, rectangles=20, method="right")
    assert left["riemann_sum"] < 2
    assert right["riemann_sum"] > 2


def test_negative_signed_area_is_preserved():
    result = integral_profile("-x", 0, 2, rectangles=50)
    assert result["exact_value"] == pytest.approx(-2)
    assert result["riemann_sum"] < 0


@pytest.mark.parametrize("lower,upper", [(1, 1), (2, 1), (math.inf, 3)])
def test_invalid_bounds(lower, upper):
    with pytest.raises(ValueError):
        integral_profile("x", lower, upper)


def test_invalid_method_and_rectangle_count():
    with pytest.raises(ValueError):
        integral_profile("x", 0, 1, method="trapezoid")
    with pytest.raises(ValueError):
        integral_profile("x", 0, 1, rectangles=0)


def test_curve_arrays_match_sample_count():
    result = integral_profile("sin(x)", 0, math.pi, samples=123)
    assert len(result["x"]) == 123
    assert result["y"].shape == result["x"].shape
    assert np.isfinite(result["y"]).all()
