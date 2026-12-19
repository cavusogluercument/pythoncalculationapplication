"""Sample real-valued functions for scientific plots."""

import numpy as np
import sympy as sp

from .calculus import X, parse


def sample(expression, lower=-10, upper=10, count=1000):
    if not np.isfinite([lower, upper]).all() or lower >= upper:
        raise ValueError("Enter finite, increasing bounds.")
    if not 2 <= count <= 10000:
        raise ValueError("Invalid sample count.")
    expr = parse(expression)
    x = np.linspace(lower, upper, count)
    function = sp.lambdify(X, expr, modules="numpy")
    with np.errstate(all="ignore"):
        y = np.asarray(function(x), dtype=complex)
    y = np.broadcast_to(y, x.shape)
    real = np.where((np.abs(y.imag) < 1e-10) & np.isfinite(y.real), y.real, np.nan)
    return x, real


def intersections(x, first_y, second_y):
    """Estimate crossings between sampled curves using linear interpolation."""
    x = np.asarray(x, dtype=float)
    first_y = np.asarray(first_y, dtype=float)
    second_y = np.asarray(second_y, dtype=float)
    if x.ndim != 1 or first_y.shape != x.shape or second_y.shape != x.shape:
        raise ValueError("Intersection inputs must be equally sized one-dimensional arrays.")
    if len(x) < 2 or not np.isfinite(x).all():
        raise ValueError("At least two finite x samples are required.")
    difference = first_y - second_y
    valid = np.isfinite(difference)
    points = []
    for index in range(len(x) - 1):
        if not (valid[index] and valid[index + 1]):
            continue
        left, right = difference[index], difference[index + 1]
        if left == 0:
            point = (float(x[index]), float(first_y[index]))
        elif left * right < 0:
            fraction = -left / (right - left)
            cross_x = x[index] + fraction * (x[index + 1] - x[index])
            cross_y = first_y[index] + fraction * (first_y[index + 1] - first_y[index])
            point = (float(cross_x), float(cross_y))
        else:
            continue
        if not points or abs(point[0] - points[-1][0]) > 1e-9:
            points.append(point)
    if valid[-1] and difference[-1] == 0:
        points.append((float(x[-1]), float(first_y[-1])))
    return points
