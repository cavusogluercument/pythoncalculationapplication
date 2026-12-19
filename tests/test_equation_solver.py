import sympy as sp
import pytest

from calc_suite.equation_solver import solve_linear_system, solve_polynomial


def test_quadratic_roots_and_factor():
    roots, factor, degree = solve_polynomial("x^2-5*x+6=0")
    assert set(roots) == {2, 3}
    assert factor == (sp.Symbol("x", real=True)-2)*(sp.Symbol("x", real=True)-3)
    assert degree == 2


def test_reject_non_polynomial():
    with pytest.raises(ValueError):
        solve_polynomial("sin(x)=0")


def test_linear_system():
    result, matrix, vector = solve_linear_system(["x+y=3", "2*x-y=0"])
    assert result == sp.FiniteSet((sp.Integer(1), sp.Integer(2)))
    assert matrix.shape == (2, 2)


def test_inconsistent_system():
    result, _, _ = solve_linear_system(["x=1", "x=2"], ("x",))
    assert result is sp.EmptySet
