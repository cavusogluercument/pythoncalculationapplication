import pytest
import sympy as sp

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
    result, matrix, _vector = solve_linear_system(["x+y=3", "2*x-y=0"])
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



def test_three_variable_linear_system():
    result, matrix, vector = solve_linear_system(
        ["x+y+z=6", "x-y=0", "y-z=0"], ("x", "y", "z")
    )
    assert result == sp.FiniteSet((2, 2, 2))
    assert matrix.shape == (3, 3)
    assert vector.shape == (3, 1)


def test_three_variable_system_with_complex_coefficients_not_supported():
    with pytest.raises(ValueError):
        solve_linear_system(["x+y+z=1", "x*y=2"], ("x", "y", "z"))


def test_reject_variable_not_selected():
    with pytest.raises(ValueError):
        solve_linear_system(["x+z=2"], ("x", "y"))


def test_two_variable_order_is_respected():
    result, _, _ = solve_linear_system(["x+2*y=5", "3*x-y=4"], ("y", "x"))
    assert result == sp.FiniteSet((sp.Rational(11, 7), sp.Rational(13, 7)))

def test_complex_polynomial_roots():
    roots, _, _ = solve_polynomial("x^2+1=0")
    assert set(roots) == {sp.I, -sp.I}


def test_polynomial_selected_variable():
    roots, _, degree = solve_polynomial("y^2-4=0", "y")
    assert set(roots) == {-2, 2}
    assert degree == 2
    with pytest.raises(ValueError):
        solve_polynomial("x+y=0", "y")
