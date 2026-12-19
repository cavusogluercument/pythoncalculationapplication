"""Symbolic calculus with a restricted arithmetic expression parser."""

import ast

import sympy as sp

X = sp.Symbol("x", real=True)
FUNCTIONS = {name: getattr(sp, name) for name in ("sin", "cos", "tan", "exp", "log", "sqrt", "asin", "acos", "atan", "Abs")}


def parse(expression):
    if len(expression) > 300:
        raise ValueError("Expression is too long.")
    tree = ast.parse(expression.strip().replace("^", "**"), mode="eval")

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return sp.Rational(str(node.value))
        if isinstance(node, ast.Name) and node.id in ("x", "y", "z", "pi", "E"):
            return {"x": X, "y": sp.Symbol("y", real=True), "z": sp.Symbol("z", real=True), "pi": sp.pi, "E": sp.E}[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp):
            a, b = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div):
                return a / b
            if isinstance(node.op, ast.Pow):
                if b.is_number and (b.is_finite is not True or abs(b) > 100):
                    raise ValueError("Exponent is too large.")
                return a ** b
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in FUNCTIONS and len(node.args) == 1 and not node.keywords):
            return FUNCTIONS[node.func.id](visit(node.args[0]))
        raise ValueError("Unsupported expression.")

    return visit(tree.body)


def derivative(expression):
    return sp.diff(parse(expression), X)


def integral(expression, lower=None, upper=None):
    expr = parse(expression)
    if lower is None and upper is None:
        return sp.integrate(expr, X)
    if lower is None or upper is None:
        raise ValueError("Both integration bounds are required.")
    a, b = parse(str(lower)), parse(str(upper))
    if a.free_symbols or b.free_symbols:
        raise ValueError("Bounds must be constants.")
    return sp.integrate(expr, (X, a, b))


def limit(expression, point, direction="+-"):
    return sp.limit(parse(expression), X, parse(str(point)), dir=direction)


def taylor(expression, center=0, order=5):
    """Return a Taylor polynomial of the requested degree."""
    if not isinstance(order, int) or not 0 <= order <= 20:
        raise ValueError("Taylor degree must be between 0 and 20.")
    point = parse(str(center))
    if point.free_symbols:
        raise ValueError("Expansion center must be constant.")
    return sp.series(parse(expression), X, point, order + 1).removeO()


def integral_explanation(expression):
    """Explain supported elementary integration rules."""
    expr = parse(expression)
    terms = sp.Add.make_args(sp.expand(expr))
    steps = []
    for term in terms:
        coefficient, power = term.as_coeff_exponent(X)
        if not coefficient.has(X) and power.is_Rational:
            if power == -1:
                steps.append(f"Logarithm rule: {term} -> {coefficient}*log(Abs(x))")
            else:
                steps.append(f"Power rule: {term} -> {coefficient * X**(power+1)/(power+1)}")
        else:
            steps.append(f"Symbolic integration: {term} -> {sp.integrate(term, X)}")
    return steps
