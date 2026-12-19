import pytest
import sympy as sp

from calc_suite.calculus import X, derivative, integral, integral_explanation, limit, parse, taylor
from calc_suite.formula_tools import calculation_steps


def test_derivative():
    assert derivative("x^3") == 3 * X**2


def test_integral():
    assert integral("x^2+2*x", 0, 2) == sp.Rational(20, 3)


def test_indefinite():
    assert integral("cos(x)") == sp.sin(X)


def test_limit():
    assert limit("sin(x)/x", 0) == 1


def test_reject_calls():
    with pytest.raises(ValueError):
        parse("__import__('os')")


def test_taylor():
    assert taylor("exp(x)", 0, 3) == 1 + X + X**2/2 + X**3/6


def test_explanation():
    assert "Power rule" in integral_explanation("x^2")[0]



def test_derivative_solution_steps_include_power_rule_and_result():
    steps = calculation_steps("x^3 + 2*x", "Derivative")
    assert any("Power rule" in step for step in steps)
    assert any("f'(x) = 3*x**2 + 2" in step for step in steps)


def test_definite_integral_steps_include_fundamental_theorem():
    steps = calculation_steps("x^2", "Definite integral", "0", "3")
    assert any("Fundamental Theorem" in step for step in steps)
    assert any("9" in step for step in steps)


def test_taylor_steps_list_coefficients():
    steps = calculation_steps("exp(x)", "Taylor polynomial", "0", "3")
    assert any("Order 3" in step for step in steps)
    assert any("x**3/6" in step for step in steps)


def test_limit_steps_explain_approach_point():
    steps = calculation_steps("sin(x)/x", "Limit", "0")
    assert any("x → 0" in step for step in steps)
    assert any("Result: 1" in step for step in steps)
