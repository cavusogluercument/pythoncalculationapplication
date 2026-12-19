"""Equation and small linear-system solving helpers."""

import sympy as sp

from .calculus import X, parse


def solve_polynomial(equation: str, variable: str = "x"):
    """Solve a single polynomial equation over the complex numbers."""
    if variable not in {"x", "y", "z"}:
        raise ValueError("Variable must be x, y or z.")
    symbol = sp.Symbol(variable, real=True)
    parts = equation.split("=")
    if len(parts) == 1:
        parts.append("0")
    if len(parts) != 2:
        raise ValueError("Enter exactly one equation.")
    # The shared parser is intentionally restricted to x; substitute the
    # selected variable through a local, explicit symbol mapping.
    left = parse(parts[0])
    right = parse(parts[1])
    expr = sp.expand((left - right).subs(X, symbol))
    if not expr.is_polynomial(symbol):
        raise ValueError("Only polynomial equations are supported.")
    degree = sp.degree(expr, symbol)
    if degree is sp.S.NegativeInfinity or degree > 20:
        raise ValueError("Polynomial degree must be between 0 and 20.")
    return sp.solve(sp.Eq(expr, 0), symbol), sp.factor(expr), degree


def solve_linear_system(equations: list[str], variables: tuple[str, ...] = ("x", "y")):
    """Solve linear equations such as ['x+y=3', '2*x-y=0']."""
    if not 1 <= len(variables) <= 6 or any(v not in {"x", "y", "z"} for v in variables):
        raise ValueError("Choose between one and three supported variables.")
    if len(set(variables)) != len(variables):
        raise ValueError("Variables must be unique.")
    symbols = {name: sp.Symbol(name, real=True) for name in variables}
    rows = []
    for equation in equations:
        parts = equation.split("=")
        if len(parts) != 2:
            raise ValueError("Each equation must contain exactly one equals sign.")
        expr = sp.expand((parse(parts[0]) - parse(parts[1])).subs(X, symbols["x"]))
        # Current expression grammar supports x; replace x with selected first
        # variable, then reject symbols outside the requested variable set.
        expr = expr.subs(X, symbols[variables[0]])
        if expr.free_symbols - set(symbols.values()):
            raise ValueError("Equation contains an unsupported variable.")
        rows.append(expr)
    matrix, vector = sp.linear_eq_to_matrix(rows, list(symbols.values()))
    if any(not sp.Poly(row, *symbols.values()).total_degree() <= 1 for row in rows):
        raise ValueError("Only linear systems are supported.")
    return sp.linsolve((matrix, vector), list(symbols.values())), matrix, vector
