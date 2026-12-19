"""Numerical and symbolic definite-integral visualization helpers."""

import math

import numpy as np
import sympy as sp

from .calculus import X, integral, parse


def integral_profile(expression, lower, upper, *, samples=800, rectangles=20,
                     method="midpoint"):
    """Return curve samples, symbolic integral and a Riemann-sum approximation."""
    a, b = float(lower), float(upper)
    if not math.isfinite(a) or not math.isfinite(b) or a >= b:
        raise ValueError("Integration bounds must be finite and lower must be smaller than upper.")
    if not 2 <= samples <= 10000:
        raise ValueError("Plot sample count must be between 2 and 10000.")
    if not 1 <= rectangles <= 500:
        raise ValueError("Rectangle count must be between 1 and 500.")
    if method not in ("left", "right", "midpoint"):
        raise ValueError("Riemann method must be left, right or midpoint.")

    expr = parse(expression)
    function = sp.lambdify(X, expr, modules="numpy")
    x = np.linspace(a, b, samples)
    with np.errstate(all="ignore"):
        y = np.asarray(function(x), dtype=float)
    y = np.array(np.broadcast_to(y, x.shape), dtype=float, copy=True)
    y[~np.isfinite(y)] = np.nan

    width = (b - a) / rectangles
    edges = np.linspace(a, b, rectangles + 1)
    if method == "left":
        points = edges[:-1]
    elif method == "right":
        points = edges[1:]
    else:
        points = (edges[:-1] + edges[1:]) / 2
    with np.errstate(all="ignore"):
        heights = np.asarray(function(points), dtype=float)
    heights = np.broadcast_to(heights, points.shape)
    if not np.isfinite(heights).all():
        raise ValueError("The function is not finite at one or more Riemann sample points.")
    approximation = float(np.sum(heights) * width)
    exact = integral(expression, str(a), str(b))
    exact_value = None
    if exact.is_number and exact.is_real is not False:
        try:
            candidate = float(exact.evalf(15))
            exact_value = candidate if math.isfinite(candidate) else None
        except (TypeError, ValueError, OverflowError):
            exact_value = None
    return {
        "expression": str(expr), "lower": a, "upper": b,
        "x": x, "y": y, "edges": edges, "sample_points": points,
        "heights": heights, "rectangle_width": width,
        "riemann_method": method, "riemann_sum": approximation,
        "symbolic_result": sp.sstr(exact), "exact_value": exact_value,
        "absolute_error": abs(approximation - exact_value) if exact_value is not None else None,
    }
