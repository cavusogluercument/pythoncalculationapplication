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
    """Solve a linear system in any selected subset of x, y and z."""
    if not 1 <= len(variables) <= 3 or any(v not in {"x", "y", "z"} for v in variables):
        raise ValueError("Choose between one and three variables: x, y and z.")
    if len(set(variables)) != len(variables):
        raise ValueError("Variables must be unique.")
    if not equations:
        raise ValueError("Enter at least one equation.")

    symbols = {name: sp.Symbol(name, real=True) for name in variables}
    rows = []
    allowed = set(symbols.values())
    for equation in equations:
        parts = equation.split("=")
        if len(parts) != 2:
            raise ValueError("Each equation must contain exactly one equals sign.")
        expr = sp.expand(parse(parts[0]) - parse(parts[1]))
        if expr.free_symbols - allowed:
            raise ValueError("Equation contains a variable not selected in the variables field.")
        try:
            polynomial = sp.Poly(expr, *symbols.values())
        except sp.PolynomialError as error:
            raise ValueError("Only linear equations are supported.") from error
        if polynomial.total_degree() > 1:
            raise ValueError("Only linear equations are supported.")
        rows.append(expr)

    matrix, vector = sp.linear_eq_to_matrix(rows, list(symbols.values()))
    return sp.linsolve((matrix, vector), list(symbols.values())), matrix, vector



def polynomial_solution_steps(equation: str, variable: str = "x"):
    """Return a transparent coefficient/discriminant/root verification trace."""
    roots, factorization, degree = solve_polynomial(equation, variable)
    symbol = sp.Symbol(variable, real=True)
    parts = equation.split("=")
    right = parts[1] if len(parts) == 2 else "0"
    left = parts[0]
    expr = sp.expand((parse(left) - parse(right)).subs(X, symbol))
    poly = sp.Poly(expr, symbol)
    steps = [
        f"1. Move every term to the left: {sp.sstr(expr)} = 0.",
        f"2. Identify the polynomial degree: {degree}.",
        f"3. Factorization: {sp.sstr(factorization)}.",
    ]
    if degree == 1:
        a, b = poly.all_coeffs()
        steps.extend([
            f"4. Coefficients: a = {a}, b = {b}.",
            f"5. Isolate the variable: {variable} = {-b}/{a} = {sp.simplify(-b/a)}.",
        ])
    elif degree == 2:
        a, b, constant = poly.all_coeffs()
        discriminant = sp.simplify(b**2 - 4*a*constant)
        steps.extend([
            f"4. Read coefficients: a = {a}, b = {b}, c = {constant}.",
            f"5. Calculate discriminant: Δ = b² − 4ac = {discriminant}.",
            "6. Apply the quadratic formula: (-b ± √Δ) / (2a).",
            f"7. Roots: {', '.join(sp.sstr(root) for root in roots) if roots else 'No roots returned'}.",
        ])
    else:
        steps.append("4. Solve the polynomial symbolically over the complex numbers.")
        steps.append(f"5. Roots: {', '.join(sp.sstr(root) for root in roots) if roots else 'No roots returned'}.")
    for root in roots:
        residual = sp.simplify(expr.subs(symbol, root))
        steps.append(f"Verification: substitute {variable} = {sp.sstr(root)} → residual {sp.sstr(residual)}.")
    return steps


def linear_system_steps(equations: list[str], variables: tuple[str, ...] = ("x", "y")):
    """Return coefficient matrix, augmented matrix, RREF and solution-set explanation."""
    solution, matrix, vector = solve_linear_system(equations, variables)
    augmented = matrix.row_join(vector)
    reduced, pivots = augmented.rref()
    steps = [
        "1. Convert each equation to standard form (all variable terms on the left).",
        f"2. Coefficient matrix A = {sp.sstr(matrix)}.",
        f"3. Constant vector b = {sp.sstr(vector)}.",
        f"4. Form augmented matrix [A | b] = {sp.sstr(augmented)}.",
        f"5. Reduce the augmented matrix to RREF = {sp.sstr(reduced)}.",
        f"6. Pivot columns: {pivots}.",
        f"7. Solution set: {sp.sstr(solution)}.",
    ]
    if solution is sp.EmptySet:
        steps.append("Conclusion: the system is inconsistent; no solution exists.")
    elif len(pivots) < len(variables):
        steps.append("Conclusion: at least one free variable exists; the system has infinitely many solutions unless constraints reduce it.")
    else:
        steps.append("Conclusion: every variable has a pivot; the solution is unique.")
    return {"solution": solution, "matrix": matrix, "vector": vector,
            "augmented_rref": reduced, "steps": steps}
