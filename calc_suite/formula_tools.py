"""LaTeX rendering and transparent elementary derivative steps."""

import sympy as sp

from .calculus import X, parse


def to_latex(expression: str) -> str:
    """Convert a supported expression to display-ready LaTeX."""
    return sp.latex(parse(expression))


def derivative_steps(expression: str) -> list[str]:
    """Describe common derivative rules; clearly label fallback symbolic steps."""
    expr = sp.expand(parse(expression))
    steps = []
    for term in sp.Add.make_args(expr):
        coefficient, power = term.as_coeff_exponent(X)
        if not coefficient.has(X) and power.is_Rational:
            if power == 0:
                steps.append(f"Constant rule: d({term})/dx = 0")
            else:
                steps.append(
                    f"Power rule: d({term})/dx = {sp.simplify(coefficient * power * X**(power - 1))}"
                )
        elif term.func == sp.sin:
            steps.append(f"Chain rule: d(sin(u))/dx = cos(u) * u'; here u = {term.args[0]}")
        elif term.func == sp.cos:
            steps.append(f"Chain rule: d(cos(u))/dx = -sin(u) * u'; here u = {term.args[0]}")
        elif term.func == sp.exp:
            steps.append(f"Chain rule: d(exp(u))/dx = exp(u) * u'; here u = {term.args[0]}")
        elif term.func == sp.log:
            steps.append(f"Chain rule: d(log(u))/dx = u'/u; here u = {term.args[0]}")
        else:
            steps.append(f"Symbolic rule application: {term} -> {sp.diff(term, X)}")
    steps.append(f"Combine and simplify: f'(x) = {sp.diff(expr, X)}")
    return steps
