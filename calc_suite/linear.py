"""Small matrix operations without third-party dependencies."""

import math


def determinant2(a: float, b: float, c: float, d: float) -> float:
    if not all(map(math.isfinite, (a, b, c, d))):
        raise ValueError("Inputs must be finite.")
    return a * d - b * c


def solve2(a: float, b: float, c: float, d: float, e: float, f: float) -> tuple[float, float]:
    if not all(map(math.isfinite, (e, f))):
        raise ValueError("Inputs must be finite.")
    det = determinant2(a, b, c, d)
    if det == 0:
        raise ValueError("The system has no unique solution.")
    return ((e * d - b * f) / det, (a * f - e * c) / det)
