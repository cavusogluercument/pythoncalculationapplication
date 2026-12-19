import pytest
import sympy as sp

from calc_suite.calculus import X, derivative, integral, integral_explanation, limit, parse, taylor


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
