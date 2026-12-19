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



def calculation_steps(expression: str, operation: str, lower=None, upper=None) -> list[str]:
    """Build a transparent, rule-labelled solution outline for the calculus workspace."""
    expr = parse(expression)
    steps = [f"1. Parse the input: f(x) = {sp.sstr(expr)}"]
    if operation == "Derivative":
        expanded = sp.expand(expr)
        terms = sp.Add.make_args(expanded)
        steps.append("2. Differentiate term by term using linearity.")
        for term in terms:
            coefficient, power = term.as_coeff_exponent(X)
            if not coefficient.has(X) and power.is_Rational:
                if power == 0:
                    steps.append(f"   Constant rule: d({term})/dx = 0.")
                else:
                    steps.append(
                        f"   Power rule: d({term})/dx = "
                        f"{sp.sstr(sp.simplify(coefficient * power * X**(power - 1)))}."
                    )
            elif term.func == sp.sin:
                u = term.args[0]
                steps.append(f"   Chain rule: d(sin(u))/dx = cos(u)·u'; u = {sp.sstr(u)}.")
            elif term.func == sp.cos:
                u = term.args[0]
                steps.append(f"   Chain rule: d(cos(u))/dx = −sin(u)·u'; u = {sp.sstr(u)}.")
            elif term.func == sp.exp:
                u = term.args[0]
                steps.append(f"   Chain rule: d(exp(u))/dx = exp(u)·u'; u = {sp.sstr(u)}.")
            elif term.func == sp.log:
                u = term.args[0]
                steps.append(f"   Chain rule: d(log(u))/dx = u'/u; u = {sp.sstr(u)}.")
            elif term.is_Mul:
                steps.append(f"   Product structure detected: {sp.sstr(term)}; apply the product rule.")
            elif term.is_Pow and term.base.has(X) and term.exp.has(X):
                steps.append(f"   Variable base and exponent: {sp.sstr(term)}; logarithmic differentiation may be used.")
            else:
                steps.append(f"   Apply the appropriate symbolic derivative rules to {sp.sstr(term)}.")
        steps.append(f"3. Combine and simplify: f'(x) = {sp.sstr(sp.diff(expr, X))}.")
    elif operation in ("Indefinite integral", "Definite integral"):
        steps.append("2. Use linearity: integrate the expanded terms separately.")
        for rule in __import__("calc_suite.calculus", fromlist=["integral_explanation"]).integral_explanation(expression):
            steps.append("   " + rule)
        antiderivative = sp.integrate(expr, X)
        steps.append(f"3. Symbolic antiderivative: F(x) = {sp.sstr(antiderivative)}.")
        if operation == "Indefinite integral":
            steps.append("4. Add the integration constant: F(x) + C.")
            steps.append(f"5. Verification: simplify(F'(x) − f(x)) = {sp.sstr(sp.simplify(sp.diff(antiderivative, X) - expr))}.")
        else:
            a, b = parse(str(lower)), parse(str(upper))
            if a.free_symbols or b.free_symbols:
                raise ValueError("Bounds must be constants.")
            value = sp.integrate(expr, (X, a, b))
            steps.append(f"4. Apply the Fundamental Theorem of Calculus: F({sp.sstr(b)}) − F({sp.sstr(a)}).")
            steps.append(f"5. Evaluate: {sp.sstr(value)}.")
    elif operation == "Limit":
        point = parse(str(lower))
        value = sp.limit(expr, X, point)
        steps.extend([
            f"2. Identify the approach point: x → {sp.sstr(point)}.",
            "3. Evaluate the limit using symbolic limit rules (the engine selects a valid method).",
            f"4. Result: {sp.sstr(value)}.",
        ])
    elif operation == "Taylor polynomial":
        center = parse(str(lower))
        degree = int(upper)
        if center.free_symbols or not 0 <= degree <= 20:
            raise ValueError("Taylor center must be constant and degree must be 0 to 20.")
        series = sp.series(expr, X, center, degree + 1)
        steps.append(f"2. Expand around x = {sp.sstr(center)} through degree {degree}.")
        for k in range(degree + 1):
            derivative_value = sp.diff(expr, X, k).subs(X, center)
            coefficient = sp.simplify(derivative_value / sp.factorial(k))
            steps.append(f"   Order {k}: f^({k})({sp.sstr(center)})/{k}! = {sp.sstr(coefficient)}.")
        steps.append(f"3. Taylor polynomial: {sp.sstr(series.removeO())}.")
    else:
        raise ValueError("Unsupported calculus operation.")
    return steps
