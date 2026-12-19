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



def test_quadratic_steps_show_discriminant_and_verify_roots():
    from calc_suite.equation_solver import polynomial_solution_steps

    steps = polynomial_solution_steps("x^2-5*x+6=0")
    assert any("Δ = b² − 4ac = 1" in step for step in steps)
    assert sum("residual 0" in step for step in steps) == 2


def test_linear_steps_show_augmented_matrix_and_unique_solution():
    from calc_suite.equation_solver import linear_system_steps

    result = linear_system_steps(["x+y=3", "2*x-y=0"])
    assert "RREF" in " ".join(result["steps"])
    assert result["solution"] == sp.FiniteSet((1, 2))
    assert any("unique" in step for step in result["steps"])


def test_underdetermined_linear_system_is_reported():
    from calc_suite.equation_solver import linear_system_steps

    result = linear_system_steps(["x+y=3"])
    assert any("free variable" in step for step in result["steps"])


def test_constant_polynomial_equation_steps_do_not_crash():
    from calc_suite.equation_solver import polynomial_solution_steps

    steps = polynomial_solution_steps("5=0")
    assert any("degree: 0" in step.lower() for step in steps)
