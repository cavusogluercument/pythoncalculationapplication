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
