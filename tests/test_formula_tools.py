import sympy as sp

from calc_suite.formula_tools import derivative_steps, to_latex


def test_latex_conversion():
    assert r"x^{2}" == to_latex("x^2")


def test_derivative_power_steps():
    steps = derivative_steps("3*x^2+4")
    assert any("Power rule" in step for step in steps)
    assert "Combine and simplify: f'(x) = 6*x" in steps


def test_derivative_trig_steps():
    assert any("Chain rule" in step for step in derivative_steps("sin(x)"))
